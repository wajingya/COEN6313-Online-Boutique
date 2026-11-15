
import grpc
from unittest.mock import patch
from concurrent import futures

from genproto import demo_pb2, demo_pb2_grpc
from server import CheckoutService

import pytest

@pytest.mark.integration
def test_grpc_checkout():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=2))

    demo_pb2_grpc.add_CheckoutServiceServicer_to_server(
        CheckoutService(), server
    )

    port = server.add_insecure_port("127.0.0.1:0")
    server.start()

    try:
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

            with grpc.insecure_channel(f"127.0.0.1:{port}") as channel:
                client = demo_pb2_grpc.CheckoutServiceStub(channel)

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

                response = client.PlaceOrder(request, timeout=120)

            mock_payment.assert_called_once()
            mock_shipping.assert_called_once()
            mock_empty_cart.assert_called_once_with("demo-user-001")
            mock_email.assert_called_once()

            assert response.order.order_id
            assert response.order.shipping_tracking_id == "MOCK-TRACKING-001"

            print("gRPC Checkout Integration Test Passed")
            print("Order ID:", response.order.order_id)
            print("Tracking ID:", response.order.shipping_tracking_id)

    finally:
        server.stop(grace=0).wait()


if __name__ == "__main__":
    test_grpc_checkout()
