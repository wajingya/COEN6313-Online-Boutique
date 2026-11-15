from agent import run_decision_loop
from state import build_validated_order_state
from tools import charge_payment, ship_order, empty_cart, send_confirmation

import uuid
from genproto import demo_pb2


def execute_checkout(request):
    """
    Execute Checkout Agent v2 workflow.

    Args:
        request: demo_pb2.PlaceOrderRequest

    Returns:
        demo_pb2.PlaceOrderResponse
    """
    # TODO [MongoDB]: Create an execution record.
    # Database: checkout_agent
    # Collection: executions
    # Initial status: STARTED
    # Initialize all 11 checkpoints to False.
    # 1. Read original gRPC request
    user_id = request.user_id
    currency = request.user_currency

    address = {
        "street_address": request.address.street_address,
        "city": request.address.city,
        "state": request.address.state,
        "country": request.address.country,
        "zip_code": request.address.zip_code,
    }

    # 2. Run Gemini with read-only tools
    result = run_decision_loop(
        user_id=user_id,
        currency=currency,
        address=address,
        max_iterations=10,
    )

    # 3. Build validated order state
    state = build_validated_order_state(
        result["execution_state"]
    )

    # TODO [MongoDB]: Persist validated checkpoints.
    # CART_RETRIEVED, PRODUCTS_RETRIEVED,
    # PRODUCT_PRICES_CONVERTED, SHIPPING_QUOTED,
    # SHIPPING_COST_CONVERTED, TOTAL_CALCULATED.


    # Validate tool arguments against the original request
    records = state["tool_results"]

    cart_records = [
        r for r in records if r["tool"] == "get_cart"
    ]

    if len(cart_records) != 1:
        raise ValueError("Invalid cart retrieval")

    if cart_records[0]["arguments"]["user_id"] != user_id:
        raise ValueError("Cart user ID mismatch")

    cart_items = cart_records[0]["result"]["items"]

    quote_records = [
        r for r in records if r["tool"] == "get_shipping_quote"
    ]

    if len(quote_records) != 1:
        raise ValueError("Invalid shipping quote")

    quote_args = quote_records[0]["arguments"]

    if quote_args["address"] != address:
        raise ValueError("Shipping address mismatch")

    def normalize_items(items):
        result = {}
        for item in items:
            product_id = item["product_id"]
            quantity = item["quantity"]
            if not isinstance(quantity, int) or quantity <= 0:
                raise ValueError("Invalid quantity")
            result[product_id] = result.get(product_id, 0) + quantity
        return result

    if normalize_items(quote_args["items"]) != normalize_items(cart_items):
        raise ValueError("Shipping items mismatch")

    # 4. Verify total calculation
    if not state["total_validated"]:
        raise RuntimeError("Order total validation failed")

    # TODO: Verify trusted cart, address and conversion data

    # 4. Payment preparation
    # Only use the total calculated by Python.
    payment_amount = state["total"]

    if not state["total_validated"]:
        raise RuntimeError("Payment amount is not validated")

    # Do not take payment details from Gemini.
    credit_card = {
        "credit_card_number": request.credit_card.credit_card_number,
        "credit_card_cvv": request.credit_card.credit_card_cvv,
        "credit_card_expiration_year": request.credit_card.credit_card_expiration_year,
        "credit_card_expiration_month": request.credit_card.credit_card_expiration_month,
    }

    # 5. Simulated Payment
    if state["payment_attempted"]:
        raise RuntimeError("Duplicate payment attempt")

    state["payment_attempted"] = True

    payment_result = charge_payment(
        amount=payment_amount,
        credit_card=credit_card,
    )

    state["payment_confirmed"] = True
    state["transaction_id"] = payment_result["transaction_id"]
    state["checkpoints"]["PAYMENT_CONFIRMED"] = True

    # 6. Simulated Shipping
    shipping_result = ship_order(
        address=address,
        items=[
            {
                "product_id": item["product_id"],
                "quantity": item["quantity"],
            }
            for item in state["items"]
        ],
    )

    state["checkpoints"]["SHIPMENT_CONFIRMED"] = True

    # 7. Build OrderResult
    order = build_order_result(
        state,
        shipping_result["tracking_id"],
    )

    state["checkpoints"]["ORDER_RESULT_VALID"] = True

    # 8. Clear cart after successful checkout
    empty_cart(user_id)

    state["checkpoints"]["CART_CLEARED"] = True

    # 9. Send order confirmation email
    send_confirmation(
        email=request.email,
        order=order,
    )

    state["checkpoints"]["EMAIL_SENT"] = True

    # TODO [MongoDB]: Persist payment, shipping and order checkpoints.
    # PAYMENT_CONFIRMED, SHIPMENT_CONFIRMED, ORDER_RESULT_VALID.
    # Update execution status to COMPLETED only after
    # all 9 required checkpoints have passed.

    return demo_pb2.PlaceOrderResponse(order=order)


def build_order_result(state, tracking_id):
    if not tracking_id:
        raise ValueError("Missing tracking ID")

    if not state["total_validated"]:
        raise ValueError("Order total not validated")

    order_items = []

    for item in state["items"]:
        order_items.append(
            demo_pb2.OrderItem(
                item=demo_pb2.CartItem(
                    product_id=item["product_id"],
                    quantity=item["quantity"],
                ),
                cost=demo_pb2.Money(**item["cost"]),
            )
        )

    return demo_pb2.OrderResult(
        order_id=str(uuid.uuid4()),
        shipping_tracking_id=tracking_id,
        shipping_cost=demo_pb2.Money(**state["shipping_cost"]),
        shipping_address=demo_pb2.Address(**state["address"]),
        items=order_items,
    )

    # TODO [MongoDB]: Persist non-blocking checkpoints:
    # CART_CLEARED and EMAIL_SENT.

    # TODO [MongoDB]: Update execution status to FAILED
    # when a required operation or validation fails.

    # TODO [MongoDB]: Implement database.py using PyMongo.
    # Store execution_id, status and checkpoints.
    # Do not store credit card numbers or CVV.

