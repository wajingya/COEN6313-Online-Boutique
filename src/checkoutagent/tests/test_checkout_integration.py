
from unittest.mock import patch

from genproto import demo_pb2
from checkout import execute_checkout

import pytest

@pytest.mark.integration
def test_checkout_integration():
    request = demo_pb2.PlaceOrderRequest(
        user_id="demo-user-001",
        user_currency="CAD",
        email="demo@example.com",
        address=demo_pb2.Address(
            street_address="1600 Amphitheatre Parkway",
            city="Mountain View",
            state="CA",
            country="United States",
            zip_code=94043,
        ),
    )

    with patch("checkout.charge_payment") as mock_payment, \
        patch("checkout.ship_order") as mock_shipping, \
        patch("checkout.empty_cart") as mock_empty_cart, \
        patch("checkout.send_confirmation") as mock_email:

        mock_payment.return_value = {
            "transaction_id": "MOCK-TXN-001",
            "success": True,
        }

        mock_shipping.return_value = {
            "tracking_id": "MOCK-TRACKING-001",
            "success": True,
        }

        response = execute_checkout(request)

        mock_payment.assert_called_once()
        mock_shipping.assert_called_once()
        mock_empty_cart.assert_called_once_with("demo-user-001")
        mock_email.assert_called_once()
        

    assert response.order.order_id
    assert response.order.shipping_tracking_id == "MOCK-TRACKING-001"
    assert response.order.shipping_cost.currency_code == "CAD"
    assert len(response.order.items) == 1

    print("Checkout Integration Test Passed")
    print("Order ID:", response.order.order_id)
    print("Tracking ID:", response.order.shipping_tracking_id)


if __name__ == "__main__":
    test_checkout_integration()
