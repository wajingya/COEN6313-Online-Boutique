
"""Test the connection between Checkout Execution and Evaluation."""

from unittest.mock import patch

from genproto import demo_pb2
from checkout import run_checkout_evaluation


def test_checkout_evaluation_integration(capsys):
    """Verify that one execution is evaluated using its MongoDB record."""

    execution_id = "test-execution-001"

    request = demo_pb2.PlaceOrderRequest(
        user_id="test-user",
        user_currency="CAD",
    )

    response = demo_pb2.PlaceOrderResponse(
        order=demo_pb2.OrderResult(
            order_id="order-001",
            shipping_tracking_id="tracking-001",
        )
    )

    # Simulate the MongoDB record for the current execution.
    record = {
        "execution_id": execution_id,
        "status": "COMPLETED",
        "expected_order": {
            "currency": "CAD",
            "items": [],
            "shipping_cost": {
                "currency_code": "CAD",
                "units": 0,
                "nanos": 0,
            },
        },
    }

    # Simulate the evaluation result.
    evaluation_result = {
        "execution_id": execution_id,
        "correctness": True,
        "data_consistency": True,
        "du_coverage": 100.0,
    }

    # Replace external MongoDB access and the evaluator with mocks.
    with patch("checkout.get_execution", return_value=record) as mock_get:
        with patch(
            "checkout.evaluate_execution",
            return_value=evaluation_result,
        ) as mock_evaluate:

            # Execute the evaluation integration function.
            run_checkout_evaluation(execution_id, request, response)

            # Verify that MongoDB was queried using the correct Execution ID.
            mock_get.assert_called_once_with(execution_id)

            # Verify that the evaluator received the matching record,
            # original request, and actual gRPC response.
            mock_evaluate.assert_called_once_with(
                record,
                response=response,
                request=request,
            )

    # Verify that the evaluation result was written to application logs.
    output = capsys.readouterr().out

    assert "Checkout evaluation:" in output
    assert execution_id in output
