
# =============================================================================
# Manual gRPC Integration Test — Checkout Agent v2 (Local / GKE)
# =============================================================================
#
# PURPOSE
# -------
# Submit a real PlaceOrderRequest to Checkout Agent v2 and verify that the
# gRPC response contains an Order ID and a Shipping Tracking ID.
#
# This script does NOT populate the shopping cart. A valid, non-empty cart
# must exist for the same user_id before running this test.
#
# This is a manually executed integration client, not an automated pytest
# test. It does not contain pytest test_* functions.
#
#
# 1. ACTIVATE THE LOCAL PYTHON ENVIRONMENT
# ----------------------------------------
# Run from the project root:
#
#   source src/checkoutagent/.venv/bin/activate
#
# Configure BOTH Python module paths:
#
#   export PYTHONPATH="$PWD/src/checkoutagent:$PWD/src/checkoutagent/genproto"
#
# Both paths are required because:
#   - src/checkoutagent provides the genproto package.
#   - src/checkoutagent/genproto provides demo_pb2 for the generated
#     demo_pb2_grpc.py absolute import.
#
# pytest.ini configures pytest only. It does not automatically configure
# PYTHONPATH when running this script directly with python.
#
# Verify the imports:
#
#   python -c "from genproto import demo_pb2, demo_pb2_grpc; print('Protobuf imports OK')"
#
# Expected:
#   Protobuf imports OK
#
#
# 2. VERIFY THE GKE CLUSTER
# -------------------------
#   kubectl config current-context
#
# Expected cluster:
#   online-boutique-cluster
#
# If credentials are missing or the context is incorrect:
#
#   gcloud container clusters get-credentials online-boutique-cluster \
#     --region=us-central1 \
#     --project=coen6313-onlineboutique-2026
#
# Check existing deployments:
#
#   kubectl get deployments
#
#
# 3. START REQUIRED GKE SERVICES
# ------------------------------
# Start Checkout Agent v2 and the required backend microservices:
#
#   kubectl scale deployment \
#     checkoutagent-v2 \
#     cartservice \
#     redis-cart \
#     productcatalogservice \
#     currencyservice \
#     shippingservice \
#     paymentservice \
#     emailservice \
#     --replicas=1
#
# Start the Frontend and its supporting services:
#
#   kubectl scale deployment \
#     frontend \
#     recommendationservice \
#     adservice \
#     --replicas=1
#
# Keep the automated Load Generator disabled:
#
#   kubectl scale deployment loadgenerator --replicas=0
#
# Verify readiness:
#
#   kubectl get deployments
#   kubectl get pods
#
# Wait until all required services show READY 1/1.
#
# Note:
#   Starting these Pods can incur GKE costs.
#   Do not scale all Deployments blindly.
#
#
# 4. VERIFY VERTEX AI AND MONGODB
# -------------------------------
# Enable Vertex AI if it is disabled:
#
#   gcloud services enable aiplatform.googleapis.com \
#     --project=coen6313-onlineboutique-2026
#
# Verify:
#
#   gcloud services list \
#     --enabled \
#     --project=coen6313-onlineboutique-2026 \
#     --filter="config.name=aiplatform.googleapis.com" \
#     --format="table(config.name)"
#
# Verify that the MongoDB URI is available inside the GKE container:
#
#   kubectl exec deployment/checkoutagent-v2 -- \
#     python -c 'import os; print("MONGODB_URI configured:", bool(os.getenv("MONGODB_URI")))'
#
# Expected:
#   MONGODB_URI configured: True
#
# IMPORTANT:
#   MongoDB Atlas Network Access must allow the GKE public egress IP.
#   The public IP may change; an earlier IP Access List entry might expire.
#   Never print MONGODB_URI or commit it to Git.
#
#
# 5. START THE FRONTEND PORT FORWARD
# ----------------------------------
# Open a separate Terminal and keep it running:
#
#   kubectl port-forward service/frontend 8080:80
#
# Expected:
#   Forwarding from 127.0.0.1:8080 -> 80
#
# In another Terminal on macOS:
#
#   open http://localhost:8080
#
# If port 8080 is already in use, either reuse the existing port-forward
# or choose another local port:
#
#   kubectl port-forward service/frontend 8081:80
#
# Then open:
#   http://localhost:8081
#
# Note:
#   The Frontend Service is ClusterIP. An external LoadBalancer Service
#   is not required for local browser access through port-forward.
#
#
# 6. PREPARE A NON-EMPTY SHOPPING CART
# ------------------------------------
# In the Online Boutique browser:
#
#   1. Select a product.
#   2. Click "Add to Cart".
#   3. Open the shopping cart / checkout page.
#   4. Confirm the product and quantity.
#   5. DO NOT click "Place Order".
#
# The test client will submit the Checkout request instead.
#
# Example from the verified test:
#   Product: Tank Top
#   Product ID: 66VCHSJNUP
#   Quantity: 1
#
# Product IDs can be found on the Online Boutique product/cart page.
# On the cart page, the product identifier is displayed as "SKU #...".
# Use the displayed SKU as the product_id.
#
# Do not assume the product ID is always the same in another deployment.
#
#
# 7. FIND THE FRONTEND USER ID
# ----------------------------
# The Frontend uses a browser session identifier as the CartService user_id.
#
# In Chrome:
#
#   1. Open the Online Boutique page.
#   2. Press Option + Command + I to open Developer Tools.
#   3. Select Application.
#   4. Open Storage -> Cookies.
#   5. Select http://localhost:8080 (or the active frontend origin).
#   6. Find the cookie named shop_session-id.
#   7. Copy its complete Value.
#
# Do not change or delete the cookie.
# Do not hardcode the session ID into the Python source or Git repository.
#
# In the Terminal that will run this client, enter:
#
#   read -r -p "Paste User ID: " CHECKOUT_TEST_USER_ID
#   export CHECKOUT_TEST_USER_ID
#
# Verify without printing the session ID:
#
#   python -c 'import os; print("User ID configured:", bool(os.getenv("CHECKOUT_TEST_USER_ID")))'
#
# Expected:
#   User ID configured: True
#
# IMPORTANT:
#   Run subsequent commands in the SAME Terminal so the exported variable
#   remains available.
#
#
# 8. START THE CARTSERVICE PORT FORWARD
# -------------------------------------
# Open another Terminal and keep it running:
#
#   kubectl port-forward service/cartservice 7071:7070
#
# Expected:
#   Forwarding from 127.0.0.1:7071 -> 7070
#
# Verify that the CartService contains the expected product for the user.
# Run the following Python command in the Terminal where
# CHECKOUT_TEST_USER_ID was exported:
#
#   python - <<'PY'
#   import os
#   import grpc
#   from genproto import demo_pb2, demo_pb2_grpc
#
#   with grpc.insecure_channel("localhost:7071") as channel:
#       client = demo_pb2_grpc.CartServiceStub(channel)
#       response = client.GetCart(
#           demo_pb2.GetCartRequest(
#               user_id=os.environ["CHECKOUT_TEST_USER_ID"]
#           ),
#           timeout=10,
#       )
#
#       print("Items in cart:", len(response.items))
#       for item in response.items:
#           print(
#               "Product ID:", item.product_id,
#               "Quantity:", item.quantity
#           )
#   PY
#
# Expected example:
#   Items in cart: 1
#   Product ID: 66VCHSJNUP Quantity: 1
#
# If the cart is empty:
#   - Confirm the browser cookie value.
#   - Confirm the exported CHECKOUT_TEST_USER_ID.
#   - Confirm the CartService port-forward is running.
#   - Add a product in the Frontend and check again.
#
# Do not run Checkout until the cart is non-empty.
#
#
# 9. VERIFY THE PROTOBUF REQUEST SCHEMA (OPTIONAL)
# ------------------------------------------------
# This is useful when updating the test client or Protobuf definitions.
#
#   python - <<'PY'
#   from genproto import demo_pb2
#
#   for field in demo_pb2.PlaceOrderRequest.DESCRIPTOR.fields:
#       print(field.name, field.type)
#   PY
#
# Expected PlaceOrderRequest fields:
#   user_id
#   user_currency
#   address
#   email
#   credit_card
#
# The credit_card field is a nested CreditCardInfo message.
#
# Inspect its fields:
#
#   python - <<'PY'
#   from genproto import demo_pb2
#
#   field = demo_pb2.PlaceOrderRequest.DESCRIPTOR.fields_by_name["credit_card"]
#   print("Message Type:", field.message_type.full_name)
#
#   for subfield in field.message_type.fields:
#       print(subfield.name, subfield.type)
#   PY
#
# Expected CreditCardInfo fields:
#   credit_card_number
#   credit_card_cvv
#   credit_card_expiration_year
#   credit_card_expiration_month
#
# The test client must provide a valid demo CreditCardInfo message.
# Missing credit-card information previously caused PaymentService to
# reject the request with "Invalid cardNumber property set".
#
# Never use actual payment card credentials in this test.
#
#
# 10. START THE CHECKOUT AGENT V2 PORT FORWARD
# --------------------------------------------
# Open another Terminal and keep it running:
#
#   kubectl port-forward service/checkoutagent-v2 5051:5050
#
# Expected:
#   Forwarding from 127.0.0.1:5051 -> 5050
#
# This connects directly to Checkout Agent v2 and does not depend on the
# shared checkoutservice Service Selector.
#
#
# 11. RUN THE MANUAL GKE CHECKOUT TEST
# ------------------------------------
# Confirm:
#   - Checkout Agent v2 and backend services are Ready.
#   - Vertex AI is enabled.
#   - MongoDB Atlas is reachable.
#   - The test user's cart contains at least one valid item.
#   - CreditCardInfo is populated with demo-only payment information.
#   - CHECKOUT_TEST_USER_ID is exported.
#   - Port-forward localhost:5051 -> checkoutagent-v2:5050 is active.
#
# Run from the project root, in the same Terminal where the User ID
# and PYTHONPATH were configured:
#
#   CHECKOUT_GRPC_TARGET=localhost:5051 \
#   CHECKOUT_GRPC_TIMEOUT=120 \
#   python src/checkoutagent/tests/test_client.py
#
# Alternatively, explicitly specify PYTHONPATH for this invocation:
#
#   PYTHONPATH=src/checkoutagent:src/checkoutagent/genproto \
#   CHECKOUT_GRPC_TARGET=localhost:5051 \
#   CHECKOUT_GRPC_TIMEOUT=120 \
#   python src/checkoutagent/tests/test_client.py
#
# Verified successful output format:
#
#   Order ID: <generated-order-id>
#   Tracking ID: <generated-tracking-id>
#
# The Order ID and Tracking ID are generated by the Checkout workflow.
# Their exact values will differ for each execution.
#
# IMPORTANT:
#   Run only once per prepared cart.
#   A successful Checkout can clear the shopping cart.
#   Do not automatically retry after a timeout or INTERNAL error.
#   Inspect server logs and MongoDB execution status first.
#
#
# 12. TROUBLESHOOTING
# -------------------
# A. ModuleNotFoundError: No module named 'genproto'
#    Cause: src/checkoutagent is missing from PYTHONPATH.
#
# B. ModuleNotFoundError: No module named 'demo_pb2'
#    Cause: src/checkoutagent/genproto is missing from PYTHONPATH.
#
# C. StatusCode.UNAVAILABLE / Connection refused
#    Cause: Port-forward is not running, wrong local port, or server
#    unavailable. Verify the corresponding port-forward Terminal.
#
# D. StatusCode.INTERNAL / Address and items cannot be empty
#    Cause: CartService returned an empty shopping cart.
#    Verify the browser User ID and cart contents.
#
# E. StatusCode.INTERNAL / Invalid cardNumber property set
#    Cause: CreditCardInfo was missing or invalid.
#    Verify that the request includes the nested credit_card message.
#
# F. MongoDB SSL handshake / ServerSelectionTimeoutError
#    Possible cause: GKE egress IP is not permitted in the Atlas
#    IP Access List. Check the GKE public egress IP and Atlas rules.
#    Do not disable TLS verification or expose credentials.
#
# G. StatusCode.DEADLINE_EXCEEDED
#    The gRPC timeout may be too short for Gemini and backend calls.
#    Use CHECKOUT_GRPC_TIMEOUT=120 for GKE testing.
#    Before retrying, inspect logs to avoid duplicate operations.
#
# Inspect Checkout Agent v2 logs:
#
#   kubectl logs deployment/checkoutagent-v2 --since=10m --timestamps
#
# Inspect service readiness:
#
#   kubectl get deployments
#   kubectl get pods
#
#
# 13. AFTER THE TEST
# ------------------
# Confirm successful Checkout in the service logs and, when required,
# verify the corresponding execution record in MongoDB.
#
# Stop local port-forward sessions using Ctrl+C.
#
# If the GKE environment is no longer needed, scale down the services
# according to the project shutdown runbook. Keep the Load Generator off
# during manual testing.
#
# Disabling Vertex AI and scaling Deployments to zero are separate
# operations; neither automatically deletes the GKE cluster.
#
# =============================================================================


import os
import grpc

from genproto import demo_pb2, demo_pb2_grpc


def main():
    target = os.getenv("CHECKOUT_GRPC_TARGET", "localhost:5050")

    with grpc.insecure_channel(target) as channel:
        client = demo_pb2_grpc.CheckoutServiceStub(channel)

        request = demo_pb2.PlaceOrderRequest(
            user_id=os.getenv("CHECKOUT_TEST_USER_ID", "demo-user-001"),
            user_currency="USD",
            email="someone@example.com",
            address=demo_pb2.Address(
                street_address="1600 Amphitheatre Parkway",
                city="Mountain View",
                state="CA",
                country="United States",
                zip_code=94043,
            ),
            credit_card=demo_pb2.CreditCardInfo(
                credit_card_number="4432801561520454",
                credit_card_cvv=672,
                credit_card_expiration_year=2027,
                credit_card_expiration_month=1,
            ),
        )

        timeout = int(os.getenv("CHECKOUT_GRPC_TIMEOUT", "10"))
        response = client.PlaceOrder(request, timeout=timeout)

        print("Order ID:", response.order.order_id)
        print("Tracking ID:", response.order.shipping_tracking_id)


if __name__ == "__main__":
    main()
