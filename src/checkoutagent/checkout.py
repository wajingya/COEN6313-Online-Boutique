from agent import run_decision_loop
from state import build_validated_order_state, record_invariant, record_du
from tools import charge_payment, ship_order, empty_cart, send_confirmation

from database import create_execution, update_execution, get_execution
from evaluation.checkout_evaluator import evaluate_execution
from monitoring.metrics_exporter import export_evaluation_metrics

import uuid
from genproto import demo_pb2


# Required checkpoints for successful checkout completion.
REQUIRED_CHECKPOINTS = [
    "CART_RETRIEVED",
    "PRODUCTS_RETRIEVED",
    "PRODUCT_PRICES_CONVERTED",
    "SHIPPING_QUOTED",
    "SHIPPING_COST_CONVERTED",
    "TOTAL_CALCULATED",
    "PAYMENT_CONFIRMED",
    "SHIPMENT_CONFIRMED",
    "ORDER_RESULT_VALID",
]


def normalize_items(items):
    """
    Normalize item lists into product ID-to-quantity mappings
    for order-independent comparison.
    """
    result = {}
    for item in items:
        product_id = item["product_id"]
        quantity = item["quantity"]
        if not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Invalid quantity")
        result[product_id] = result.get(product_id, 0) + quantity
    return result

def execute_checkout(request):
    """
    Execute Checkout Agent v2 workflow.

    Args:
        request: demo_pb2.PlaceOrderRequest

    Returns:
        demo_pb2.PlaceOrderResponse
    """
    # 1. Read original gRPC request
    user_id = request.user_id
    currency = request.user_currency

    # [MongoDB]: Create a MongoDB execution record with STARTED status.
    execution_id = create_execution(user_id)

    # Keep a reference to the execution state for failure persistence.
    state = None

    # Track early DU-pairs before the agent returns its execution state.
    early_coverage = {"du_coverage": []}

    # [MongoDB]: Capture failures during the required checkout workflow.
    try:

        address = {
            "street_address": request.address.street_address,
            "city": request.address.city,
            "state": request.address.state,
            "country": request.address.country,
            "zip_code": request.address.zip_code,
        }

        # 2. Run Gemini with read-only tools
        # DU-01: user_id is used by the agent decision loop.
        record_du(early_coverage, "DU-01")

        # DU-02: address is used by the agent decision loop.
        record_du(early_coverage, "DU-02")

        result = run_decision_loop(
            user_id=user_id,
            currency=currency,
            address=address,
            max_iterations=10,
        )

        # 3. Build validated order state
        state = result["execution_state"]

        # Merge early DU coverage into the returned execution state.
        for du_id in early_coverage["du_coverage"]:
            record_du(state, du_id)

        state = build_validated_order_state(state)

        # Validate tool arguments against the original request
        records = state["tool_results"]

        # Ensure that exactly one get_cart call was executed.
        cart_records = [
            r for r in records if r["tool"] == "get_cart"
        ]

        if len(cart_records) != 1:
            raise ValueError("Invalid cart retrieval")

        # Verify that the cart belongs to the requesting user.
        if cart_records[0]["arguments"]["user_id"] != user_id:
            # INV-01 — Cart User ID - False
            record_invariant(state, "INV-01", False)
            raise ValueError("Cart user ID mismatch")
        # INV-01 — Cart User ID - True
        record_invariant(state, "INV-01", True)

        cart_items = cart_records[0]["result"]["items"]

        # Ensure that exactly one shipping quote was requested.
        quote_records = [
            r for r in records if r["tool"] == "get_shipping_quote"
        ]

        if len(quote_records) != 1:
            raise ValueError("Invalid shipping quote")

        quote_args = quote_records[0]["arguments"]

        # Verify that the shipping address matches the original request.
        if quote_args["address"] != address:
            # INV-02 — Shipping Address - False
            record_invariant(state, "INV-02", False)
            raise ValueError("Shipping address mismatch")
        # INV-02 — Shipping Address - True
        record_invariant(state, "INV-02", True)


        # Verify that the shipping items match the original cart items.
        shipping_items_match = (
            normalize_items(quote_args["items"]) == normalize_items(cart_items)
        )
        # DU-03: cart_items is used in shipping item comparison.
        record_du(state, "DU-03")

        if not shipping_items_match:
            # INV-03 — Shipping Items - False
            record_invariant(state, "INV-03", False)
            raise ValueError("Shipping items mismatch")

        # INV-03 — Shipping Items - True
        record_invariant(state, "INV-03", True)


        # 4. Verify total calculation
        # DU-05: total_validated is used in the validation predicate.
        record_du(state, "DU-05")
        if not state["total_validated"]:
            raise RuntimeError("Order total validation failed")

        # [MongoDB]: Persist the first six validated checkpoints.
        update_execution(
            execution_id,
            checkpoints=state["checkpoints"],
        )

        # 4. Payment preparation
        # Only use the total calculated by Python.
        payment_amount = state["total"]

        # DU-04: validated order total is used as the payment amount.
        record_du(state, "DU-04")

        if not state["total_validated"]:
            # INV-06 — Payment Amount Consistency - False
            record_invariant(state, "INV-06", False)
            raise RuntimeError("Payment amount is not validated")

        # INV-06 — Payment Amount Consistency - True
        record_invariant(state, "INV-06", True)


        # Do not take payment details from Gemini.
        credit_card = {
            "credit_card_number": request.credit_card.credit_card_number,
            "credit_card_cvv": request.credit_card.credit_card_cvv,
            "credit_card_expiration_year": request.credit_card.credit_card_expiration_year,
            "credit_card_expiration_month": request.credit_card.credit_card_expiration_month,
        }


        # 5. Simulated Payment
        if state["payment_attempted"]:
            # INV-07 — Duplicate Payment Prevention - False
            record_invariant(state, "INV-07", False)
            raise RuntimeError("Duplicate payment attempt")

        # INV-07 — Duplicate Payment Prevention - True
        record_invariant(state, "INV-07", True)

        state["payment_attempted"] = True

        payment_result = charge_payment(
            amount=payment_amount,
            credit_card=credit_card,
        )

        state["payment_confirmed"] = True
        state["transaction_id"] = payment_result["transaction_id"]
        # DU-06: payment_result is used to retrieve the transaction ID.
        record_du(state, "DU-06")
        state["checkpoints"]["PAYMENT_CONFIRMED"] = True

        # [MongoDB]: Persist the PAYMENT_CONFIRMED checkpoint.
        update_execution(
            execution_id,
            checkpoints=state["checkpoints"],
        )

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

        # [MongoDB]: Persist the SHIPMENT_CONFIRMED checkpoint.
        update_execution(
            execution_id,
            checkpoints=state["checkpoints"],
        )

        # 7. Build OrderResult
        tracking_id = shipping_result["tracking_id"]

        # DU-07: shipping_result is used to retrieve the tracking ID.
        record_du(state, "DU-07")

        # Build and validate the final order result.
        # This also evaluates INV-08 (Non-empty Tracking ID).
        order = build_order_result(state, tracking_id)

        # Build the expected order snapshot using validated checkout data.
        expected_order = build_expected_order_snapshot(state, currency)

        # Persist the non-sensitive expected order snapshot for C4 validation.
        update_execution(
            execution_id,
            expected_order=expected_order,
        )

        state["checkpoints"]["ORDER_RESULT_VALID"] = True

        # [MongoDB]: Persist the ORDER_RESULT_VALID checkpoint.
        update_execution(
            execution_id,
            checkpoints=state["checkpoints"],
        )

        # [MongoDB]: Verify all required checkpoints before completion.
        if not all(state["checkpoints"].get(name, False) for name in REQUIRED_CHECKPOINTS):
            raise RuntimeError("Required checkout checkpoints are incomplete")


        # [MongoDB]: Persist the final invariant results and mark checkout as COMPLETED.
        update_execution(
            execution_id,
            status="COMPLETED",
            invariants=state["invariants"],
            du_coverage=state["du_coverage"],
        )

    except Exception as e:
        # [MongoDB]: Attempt to persist the FAILED status.
        try:
            # Prepare the execution failure details.
            failure_fields = {
                "status": "FAILED",
                "error": str(e),
            }
            
            if isinstance(state, dict):
                # Preserve invariant results if the execution state is available.
                if "invariants" in state:
                    failure_fields["invariants"] = state["invariants"]

                # Merge early coverage with any DU-pairs recorded in the execution state.
                coverage = list(state.get("du_coverage", []))
                for du_id in early_coverage["du_coverage"]:
                    if du_id not in coverage:
                        coverage.append(du_id)
                failure_fields["du_coverage"] = coverage
            else:
                # Preserve early DU coverage if the agent did not return its state.
                failure_fields["du_coverage"] = list(early_coverage["du_coverage"])

            # Persist the failure details to MongoDB.
            update_execution(execution_id, **failure_fields)

        except Exception as db_error:
            print(f"Failed to persist checkout failure: {db_error}")

        # Preserve the original checkout exception.
        raise


    # 8. Clear cart after successful checkout (non-blocking).
    try:
        empty_cart(user_id)
    except Exception as e:
        print(f"Cart clearing failed: {e}")
    else:
        state["checkpoints"]["CART_CLEARED"] = True

        # [MongoDB]: Persist the CART_CLEARED checkpoint.
        try:
            update_execution(
                execution_id,
                checkpoints=state["checkpoints"],
            )
        except Exception as db_error:
            print(f"Failed to persist CART_CLEARED checkpoint: {db_error}")


    # 9. Send order confirmation email (non-blocking).
    try:
        send_confirmation(
            email=request.email,
            order=order,
        )
    except Exception as e:
        print(f"Email confirmation failed: {e}")
    else:
        state["checkpoints"]["EMAIL_SENT"] = True

        # [MongoDB]: Persist the EMAIL_SENT checkpoint.
        try:
            update_execution(
                execution_id,
                checkpoints=state["checkpoints"],
            )
        except Exception as db_error:
            print(f"Failed to persist EMAIL_SENT checkpoint: {db_error}")


    # Construct the original gRPC response.
    response = demo_pb2.PlaceOrderResponse(order=order)

    # Evaluate the completed checkout independently.
    run_checkout_evaluation(execution_id, request, response)

    # Return the original response without changing the gRPC API.
    return response


def build_expected_order_snapshot(state, currency):
    """Build a non-sensitive expected order snapshot for C4 validation."""

    # Retrieve the validated items from the checkout execution state.
    items = state["items"]

    # Store only the product ID, quantity, and expected item cost.
    expected_items = []

    for item in items:
        expected_item = {
            "product_id": item["product_id"],
            "quantity": item["quantity"],
            "cost": dict(item["cost"]),
        }

        expected_items.append(expected_item)

    # Retrieve the validated shipping cost.
    shipping_cost = dict(state["shipping_cost"])

    # Construct the expected order data without personal or payment details.
    expected_order = {
        "currency": currency,
        "items": expected_items,
        "shipping_cost": shipping_cost,
    }

    return expected_order


def build_order_result(state, tracking_id):
    if not tracking_id:
        # INV-08 — Non-empty Tracking ID - False
        record_invariant(state, "INV-08", False)
        raise ValueError("Missing tracking ID")

    # INV-08 — Non-empty Tracking ID - True
    record_invariant(state, "INV-08", True)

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


def run_checkout_evaluation(execution_id, request, response):
    """Evaluate a completed checkout without affecting its gRPC response."""

    try:
        # Retrieve the MongoDB record for the current execution.
        record = get_execution(execution_id)

        if record is None:
            print(f"Evaluation skipped: execution {execution_id} not found")
            return

        # Evaluate correctness, data consistency, and DU-pair coverage.
        evaluation = evaluate_execution(
            record,
            response=response,
            request=request,
        )

        # Log the evaluation result for debugging.
        print(f"Checkout evaluation: {evaluation}")
        # Export evaluation results to Google Cloud Monitoring.
        export_evaluation_metrics(evaluation)

    except Exception as evaluation_error:
        # Evaluation failures must not affect the checkout workflow.
        print(f"Checkout evaluation failed: {evaluation_error}")
