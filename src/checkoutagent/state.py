
from decimal import Decimal


def money_to_decimal(money: dict) -> Decimal:
    return (
        Decimal(money["units"])
        + Decimal(money["nanos"]) / Decimal(1_000_000_000)
    )


def calculate_total(items: list, shipping_cost: dict) -> dict:
    currency = shipping_cost["currency_code"]

    total = money_to_decimal(shipping_cost)

    for item in items:
        price = item["cost"]

        if price["currency_code"] != currency:
            raise ValueError("Currency mismatch")

        quantity = item["quantity"]

        if not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Invalid product quantity")

        total += money_to_decimal(price) * quantity

    units = int(total)
    nanos = int((total - Decimal(units)) * Decimal(1_000_000_000))

    return {
        "currency_code": currency,
        "units": units,
        "nanos": nanos,
    }


def create_execution_state() -> dict:
    return {
        "status": "STARTED",
        "invariants": {},
        "du_coverage": [],
        "items": [],
        "shipping_cost": None,
        "total": None,
        "total_validated": False,
        "payment_attempted": False,
        "payment_confirmed": False,
        "transaction_id": None,
        "checkpoints": {
            "CART_RETRIEVED": False,
            "PRODUCTS_RETRIEVED": False,
            "PRODUCT_PRICES_CONVERTED": False,
            "SHIPPING_QUOTED": False,
            "SHIPPING_COST_CONVERTED": False,
            "TOTAL_CALCULATED": False,
            "PAYMENT_CONFIRMED": False,
            "SHIPMENT_CONFIRMED": False,
            "ORDER_RESULT_VALID": False,
            "CART_CLEARED": False,
            "EMAIL_SENT": False,
        },
    }


def record_invariant(state: dict, invariant_id: str, passed: bool) -> None:
    """
    Record an invariant check result in the execution state.
    """
    if not isinstance(passed, bool):
        raise TypeError("Invariant result must be a boolean")

    state["invariants"][invariant_id] = passed


def record_du(state: dict, du_id: str) -> None:
    """
    Record a covered Definition-Use pair in the execution state.
    """
    if du_id not in state["du_coverage"]:
        state["du_coverage"].append(du_id)


def validate_and_set_total(state: dict) -> dict:
    if not state["items"]:
        raise ValueError("No validated order items")

    if state["shipping_cost"] is None:
        raise ValueError("Shipping cost is missing")


    try:
        total = calculate_total(
            items=state["items"],
            shipping_cost=state["shipping_cost"],
        )
    except (ValueError, TypeError, KeyError):
        # INV-05 — Total Calculation Validation - False
        record_invariant(state, "INV-05", False)
        raise

    state["total"] = total
    state["total_validated"] = True
    state["checkpoints"]["TOTAL_CALCULATED"] = True
    # INV-05 — Total Calculation Validation - True
    record_invariant(state, "INV-05", True)

    return total



def build_validated_order_state(state: dict) -> dict:
    records = state["tool_results"]
    currency = state["currency"]

    def find_records(name):
        return [r for r in records if r["tool"] == name]

    # 1. Validate cart
    carts = find_records("get_cart")
    if len(carts) != 1:
        raise ValueError("Expected exactly one cart result")

    cart = carts[0]["result"]
    if cart["user_id"] != state["user_id"] or not cart["items"]:
        raise ValueError("Invalid or empty cart")

    state["checkpoints"]["CART_RETRIEVED"] = True

    # 2. Match product details and converted prices
    products = find_records("get_product")
    conversions = find_records("convert_currency")

    validated_items = []

    for cart_item in cart["items"]:
        product_id = cart_item["product_id"]

        matches = [
            r["result"] for r in products
            if r["arguments"]["product_id"] == product_id
            and r["result"]["product_id"] == product_id
        ]

        if len(matches) != 1:
            raise ValueError(f"Missing product: {product_id}")

        original_price = matches[0]["price_usd"]

        converted = [
            r["result"] for r in conversions
            if r["arguments"]["currency_code"] == original_price["currency_code"]
            and r["arguments"]["units"] == original_price["units"]
            and r["arguments"]["nanos"] == original_price["nanos"]
            and r["arguments"]["to_code"] == currency
            and r["result"]["currency_code"] == currency
        ]

        if len(converted) != 1:
            # INV-04 — Product Currency Consistency - False
            record_invariant(state, "INV-04", False)
            raise ValueError(f"Missing price conversion: {product_id}")

        validated_items.append({
            "product_id": product_id,
            "quantity": cart_item["quantity"],
            "cost": converted[0],
        })

    # INV-04 — Product Currency Consistency - True
    record_invariant(state, "INV-04", True)
    state["items"] = validated_items
    state["checkpoints"]["PRODUCTS_RETRIEVED"] = True
    state["checkpoints"]["PRODUCT_PRICES_CONVERTED"] = True

    # 3. Validate shipping quote
    quotes = find_records("get_shipping_quote")

    if len(quotes) != 1:
        raise ValueError("Expected exactly one shipping quote")

    quote = quotes[0]["result"]
    state["checkpoints"]["SHIPPING_QUOTED"] = True

    shipping_conversions = [
        r["result"] for r in conversions
        if r["arguments"]["currency_code"] == quote["currency_code"]
        and r["arguments"]["units"] == quote["units"]
        and r["arguments"]["nanos"] == quote["nanos"]
        and r["arguments"]["to_code"] == currency
        and r["result"]["currency_code"] == currency
    ]

    if len(shipping_conversions) != 1:
        raise ValueError("Missing shipping cost conversion")

    state["shipping_cost"] = shipping_conversions[0]
    state["checkpoints"]["SHIPPING_COST_CONVERTED"] = True

    # 4. Calculate total using Python
    validate_and_set_total(state)

    return state


