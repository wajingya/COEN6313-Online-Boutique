
import grpc

from genproto import demo_pb2, demo_pb2_grpc


def main():
    with grpc.insecure_channel("localhost:5050") as channel:
        client = demo_pb2_grpc.CheckoutServiceStub(channel)

        request = demo_pb2.PlaceOrderRequest(
            user_id="demo-user-001",
            user_currency="USD",
            email="someone@example.com",
            address=demo_pb2.Address(
                street_address="1600 Amphitheatre Parkway",
                city="Mountain View",
                state="CA",
                country="United States",
                zip_code=94043,
            ),
        )

        response = client.PlaceOrder(request, timeout=10)

        print("Order ID:", response.order.order_id)
        print("Tracking ID:", response.order.shipping_tracking_id)


if __name__ == "__main__":
    main()
