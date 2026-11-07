
import grpc
from concurrent import futures

# TODO 1: Import grpc and generated Protobuf modules
from genproto import demo_pb2, demo_pb2_grpc

from checkout import execute_checkout

# TODO 2: Define CheckoutService class
class CheckoutService(demo_pb2_grpc.CheckoutServiceServicer):

    # TODO 3: Implement PlaceOrder()
    def PlaceOrder(self, request, context):
        print(f"[PlaceOrder] user_id={request.user_id}")
        # print(f"[PlaceOrder] currency={request.user_currency}")

        try:
            response = execute_checkout(request)
            print("[Checkout] Order completed")
            return response

        except Exception as exc:
            print(f"[Checkout] Failed: {type(exc).__name__}: {exc}")
            context.abort(
                grpc.StatusCode.INTERNAL,
                "Checkout execution failed",
            )

        # agent_response = run_agent(
        #     user_id=request.user_id,
        #     currency=request.user_currency,
        # )

        # print("[Gemini Response]", agent_response)

        # Mock response: communication test only
        # order = demo_pb2.OrderResult(
        #     order_id="demo-order-001",
        #     shipping_tracking_id="demo-tracking-001",
        #     shipping_address=request.address,
        # )

        # return demo_pb2.PlaceOrderResponse(order=order)


def serve():
    # TODO 4: Create and register gRPC Server
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))

    demo_pb2_grpc.add_CheckoutServiceServicer_to_server(
        CheckoutService(), server
    )
    # TODO 5: Listen on port 5050 and start server
    port = server.add_insecure_port("[::]:5050")
    if port == 0:
        raise RuntimeError("Failed to bind gRPC port 5050")

    server.start()
    print("Checkout Agent v2 gRPC Server running on port 5050")

    server.wait_for_termination()


if __name__ == "__main__":
    serve()
