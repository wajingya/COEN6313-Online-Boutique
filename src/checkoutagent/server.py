
import grpc
from concurrent import futures

# TODO 1: Import grpc and generated Protobuf modules
from genproto import demo_pb2, demo_pb2_grpc

from checkout import execute_checkout

import time
import json
import uuid

# TODO 2: Define CheckoutService class
class CheckoutService(demo_pb2_grpc.CheckoutServiceServicer):

    # TODO 3: Implement PlaceOrder()
    def PlaceOrder(self, request, context):
        # Generate a unique identifier for each checkout request.
        request_id = str(uuid.uuid4())

        # Record the start time for request latency measurement.
        start_time = time.perf_counter()

        # Initialize the request status before execution.
        request_status = "INTERNAL"

        print(f"[PlaceOrder] user_id={request.user_id}")
        # print(f"[PlaceOrder] currency={request.user_currency}")

        try:
            response = execute_checkout(request)

            # Mark the request as successfully completed.
            request_status = "OK"

            print("[Checkout] Order completed")
            return response

        except Exception as exc:
            print(f"[Checkout] Failed: {type(exc).__name__}: {exc}")
            context.abort(
                grpc.StatusCode.INTERNAL,
                "Checkout execution failed",
            )

        finally:
            # Calculate the request execution time in milliseconds.
            latency_ms = (time.perf_counter() - start_time) * 1000

            # Record structured request metrics for Cloud Logging.
            print(json.dumps({
                "event": "checkout_request_completed",
                "request_id": request_id,
                "version": "v2",
                "method": "PlaceOrder",
                "status": request_status,
                "latency_ms": latency_ms,
            }), flush=True)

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
