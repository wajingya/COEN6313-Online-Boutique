
"""Evaluate Checkout Agent v2 execution evidence."""
from genproto import demo_pb2


REQUIRED_CHECKPOINTS = (
    "CART_RETRIEVED",
    "PRODUCTS_RETRIEVED",
    "PRODUCT_PRICES_CONVERTED",
    "SHIPPING_QUOTED",
    "SHIPPING_COST_CONVERTED",
    "TOTAL_CALCULATED",
    "PAYMENT_CONFIRMED",
    "SHIPMENT_CONFIRMED",
    "ORDER_RESULT_VALID",
)

REQUIRED_INVARIANTS = tuple(
    f"INV-{i:02d}" for i in range(1, 9)
)

DU_PAIRS = tuple(f"DU-{i:02d}" for i in range(1, 8))

# Summarized all 8 Inveriants to 6 Data Consistency Criteria
# D1: User Consistency
# D2: Address Consistency
# D3: Item Consistency
# D4: Currency Consistency
# D5: Payment Consistency
# D6: Shipping Consistency
CONSISTENCY_GROUPS = {
    "D1": ("INV-01",),
    "D2": ("INV-02",),
    "D3": ("INV-03",),
    "D4": ("INV-04", "INV-05"),
    "D5": ("INV-06", "INV-07"),
    "D6": ("INV-08",),
}


def all_passed(values):
    """Return True, False, or None based on available evidence."""
    values = list(values)

    if any(value is False for value in values):
        return False

    if all(value is True for value in values):
        return True

    return None


def evaluate_response(response):
    """
    Validate a normalized response result.

    The caller must provide a result from a separate
    gRPC response validator, already matched to this execution.

    Expected input:
        {"valid": True} or {"valid": False}
    """
    if response is None:
        return None

    if not isinstance(response, dict):
        raise TypeError("Response evaluation must be a dictionary")

    if type(response.get("valid")) is not bool:
        raise ValueError("Response must contain a Boolean 'valid'")

    return response["valid"]


def evaluate_execution(record: dict, response=None, request=None) -> dict:
    """Evaluate one MongoDB execution document."""
    if not isinstance(record, dict):
        raise TypeError("Execution record must be a dictionary")

    checkpoints = record.get("checkpoints") or {}
    invariants = record.get("invariants") or {}
    covered = record.get("du_coverage") or []

    # C1: Completed execution: 
    # Verify whether execution status is COMPLETED
    c1 = record.get("status") == "COMPLETED"

    # C2: All nine required checkpoints:
    # Verify whether the 9 Required Checkpoints have all passed.
    c2 = all_passed(
        checkpoints.get(name) for name in REQUIRED_CHECKPOINTS
    )

    # C3: All eight business invariants:
    # Verify whether the 8 Business Invariants have all passed
    c3 = all_passed(
        invariants.get(name) for name in REQUIRED_INVARIANTS
    )


    # C4: Validate the final gRPC response against the original
    # request and the expected order snapshot from MongoDB.
    if isinstance(response, demo_pb2.PlaceOrderResponse):
        expected_order = record.get("expected_order")

        c4 = validate_grpc_response(
            response,
            request,
            expected_order,
        )
    else:
        # Preserve compatibility with existing normalized test results.
        c4 = evaluate_response(response)

    # Preserve the agreed rule: missing response => None.
    # if the gRPC response is missing,
    # then counter the correctness of this situation as None.
    correctness = (
        None if c4 is None
        else all_passed((c1, c2, c3, c4))
    )

    # Check whether the recorded invariant results 
    # satisfy the six data consistency criteria (D1-D6).
    consistency_criteria = {} # Store the evaluation result of each criterion.
    # Iterate over each 6 Data Consistency Criteria and its associated invariant names.
    for criterion, names in CONSISTENCY_GROUPS.items():
        # Create an empty list to collect the invariant values for this criterion.
        results = []
        # Iterate over the invariant names associated with the current criterion.
        for name in names:
            results.append(invariants.get(name))

        # Evaluate whether the recorded invariant results satisfy the
        # requirements of the current data consistency criterion (D1-D6).
        # Store the criterion's evaluation result (True, False, or None).
        consistency_criteria[criterion] = all_passed(results)

    # Determine whether the checkout execution satisfies all six
    # predefined data consistency criteria (D1-D6).
    # Data consistency is satisfied only when all six criteria pass.
    data_consistency = all_passed(
        consistency_criteria.values()
    )

    # Count only recognized DU IDs, without duplicates
    covered_ids = sorted(
        # Identify which of the seven predefined DU-pairs were covered
        # during the current checkout execution.
        # Exclude undefined DU IDs and duplicate coverage records.
        set(covered).intersection(DU_PAIRS)
    )
    # Calculate the percentage of predefined DU-pairs covered
    # during the current checkout execution.
    du_coverage = len(covered_ids) / len(DU_PAIRS) * 100

    return {
        "execution_id": record.get("execution_id"),
        "criteria": {
            "C1": c1,
            "C2": c2,
            "C3": c3,
            "C4": c4,
            **consistency_criteria,
        },
        "correctness": correctness,
        "data_consistency": data_consistency,
        "du_coverage": du_coverage,
        "covered_du_pairs": covered_ids,
    }


def calculate_rates(results: list) -> dict:
    """Summarize evaluation results across executions."""
    total = len(results)

    if total == 0:
        return {
            "total": 0,
            "correctness_rate": None,
            "data_consistency_rate": None,
        }

    correct = sum(
        result["correctness"] is True for result in results
    )
    consistent = sum(
        result["data_consistency"] is True for result in results
    )

    return {
        "total": total,
        "correct": correct,
        "consistent": consistent,
        "correctness_rate": correct / total * 100,
        "data_consistency_rate": consistent / total * 100,
    }


def validate_grpc_response(response, request, expected_order):
    """Validate the final checkout response against expected order data."""

    # Verify that the original checkout request is available.
    if request is None:
        return None

    # Verify that the expected order snapshot contains required fields.
    if not isinstance(expected_order, dict):
        return None

    required_fields = {"currency", "items", "shipping_cost"}

    if not required_fields.issubset(expected_order):
        return None

    # R1: Verify that the response contains a valid OrderResult.
    # Ensure PlaceOrderResponse protobuf message type.
    if not isinstance(response, demo_pb2.PlaceOrderResponse):
        return False

    # Verify that the response contains an OrderResult message.
    if not response.HasField("order"):
        return False

    # Retrieve the final OrderResult from the gRPC response.
    order = response.order

    # R2: Verify that the returned order has a non-empty Order ID.
    if not order.order_id:
        return False

    # R3: Verify that the returned order has a non-empty Tracking ID.
    if not order.shipping_tracking_id:
        return False

    # R4: Verify that the returned shipping address matches the request.
    if order.shipping_address != request.address:
        return False

    # Retrieve the expected products recorded in the MongoDB snapshot.
    # Verify that the returned products match the expected order snapshot.
    expected_items = expected_order["items"]

    # Verify that the actual response and expected order contain
    # the same number of products.
    if len(order.items) != len(expected_items):
        return False

    # Compare products by ID, allowing a different item order.
    # Create a dictionary to organize expected products by Product ID.
    # This allows products to be compared regardless of their order.
    expected_by_id = {}

    # Iterate through each expected product in the MongoDB snapshot.
    for item in expected_items:
        # Retrieve the Product ID of the current expected product.
        product_id = item["product_id"]

        # Reject duplicate Product IDs in the expected order.
        # Each Product ID must appear only once in this representation.
        if product_id in expected_by_id:
            return False

        # Store the expected product under its Product ID.
        expected_by_id[product_id] = item

    # Record Product IDs already examined in the actual response.
    # This prevents duplicate products from being accepted.
    seen_product_ids = set()

    # Iterate through each product returned in the actual OrderResult.
    for item in order.items:
        # Retrieve the Product ID from the response's CartItem.
        product_id = item.item.product_id

        # Reject a Product ID that already appeared in the response.
        if product_id in seen_product_ids:
            return False

        seen_product_ids.add(product_id)

        # Check whether the returned product exists in the expected order.
        if product_id not in expected_by_id:
            return False

        expected_item = expected_by_id[product_id]

        # Compare the returned quantity with the expected quantity.
        if item.item.quantity != expected_item["quantity"]:
            return False

        # R5: Verify that the returned item cost matches the expected cost.
        expected_cost = demo_pb2.Money(**expected_item["cost"])

        # Compare the actual item cost with the expected item cost.
        # Both currency and monetary values must match.
        if item.cost != expected_cost:
            return False

        # Verify that the item's currency matches the requested
        # order currency recorded in the expected snapshot.
        if item.cost.currency_code != expected_order["currency"]:
            return False

    # R5: Verify that the returned shipping cost matches the expected cost.
    expected_shipping = demo_pb2.Money(
        **expected_order["shipping_cost"]
    )

    # Verify the shipping cost in the actual response matches
    # with the expected shipping cost from MongoDB.
    if order.shipping_cost != expected_shipping:
        return False

    # Verify that the shipping cost uses the expected order currency.
    if order.shipping_cost.currency_code != expected_order["currency"]:
        return False

    return True
