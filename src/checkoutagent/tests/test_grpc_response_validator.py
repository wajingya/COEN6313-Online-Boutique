
"""Unit tests for C4 gRPC response validation."""

from genproto import demo_pb2
from evaluation.checkout_evaluator import validate_grpc_response


def build_test_data():
    """Create a valid checkout request, response, and expected snapshot."""

    address = demo_pb2.Address(
        street_address="123 Test Street",
        city="Montreal",
        state="QC",
        country="Canada",
        zip_code=12345,
    )

    request = demo_pb2.PlaceOrderRequest(
        user_id="test-user",
        user_currency="CAD",
        address=address,
    )

    expected_order = {
        "currency": "CAD",
        "items": [
            {
                "product_id": "product-001",
                "quantity": 2,
                "cost": {
                    "currency_code": "CAD",
                    "units": 20,
                    "nanos": 0,
                },
            }
        ],
        "shipping_cost": {
            "currency_code": "CAD",
            "units": 5,
            "nanos": 0,
        },
    }

    order = demo_pb2.OrderResult(
        order_id="order-001",
        shipping_tracking_id="tracking-001",
        shipping_address=address,
        shipping_cost=demo_pb2.Money(
            currency_code="CAD",
            units=5,
            nanos=0,
        ),
        items=[
            demo_pb2.OrderItem(
                item=demo_pb2.CartItem(
                    product_id="product-001",
                    quantity=2,
                ),
                cost=demo_pb2.Money(
                    currency_code="CAD",
                    units=20,
                    nanos=0,
                ),
            )
        ],
    )

    response = demo_pb2.PlaceOrderResponse(order=order)

    return response, request, expected_order


def test_valid_grpc_response():
    """C4 passes when the final response matches expected data."""
    response, request, expected_order = build_test_data()

    result = validate_grpc_response(response, request, expected_order)

    assert result is True


def test_missing_order():
    """R1 fails when the response does not contain an order."""
    response, request, expected_order = build_test_data()

    response.ClearField("order")

    assert validate_grpc_response(
        response, request, expected_order
    ) is False


def test_missing_order_id_or_tracking_id():
    """R2 and R3 reject missing order identifiers."""

    response, request, expected_order = build_test_data()
    response.order.order_id = ""

    assert validate_grpc_response(
        response, request, expected_order
    ) is False

    response, request, expected_order = build_test_data()
    response.order.shipping_tracking_id = ""

    assert validate_grpc_response(
        response, request, expected_order
    ) is False


def test_wrong_address_or_quantity():
    """R4 rejects an incorrect shipping address or product quantity."""

    response, request, expected_order = build_test_data()
    response.order.shipping_address.city = "Toronto"

    assert validate_grpc_response(
        response, request, expected_order
    ) is False

    response, request, expected_order = build_test_data()
    response.order.items[0].item.quantity = 99

    assert validate_grpc_response(
        response, request, expected_order
    ) is False


def test_wrong_cost_or_product():
    """R4 and R5 reject incorrect product details or costs."""

    response, request, expected_order = build_test_data()
    response.order.items[0].item.product_id = "wrong-product"

    assert validate_grpc_response(
        response, request, expected_order
    ) is False

    response, request, expected_order = build_test_data()
    response.order.items[0].cost.units = 999

    assert validate_grpc_response(
        response, request, expected_order
    ) is False

    response, request, expected_order = build_test_data()
    response.order.shipping_cost.units = 999

    assert validate_grpc_response(
        response, request, expected_order
    ) is False


def test_missing_expected_order():
    """C4 remains unknown when the expected snapshot is unavailable."""

    response, request, expected_order = build_test_data()

    assert validate_grpc_response(
        response, request, None
    ) is None
