# Module 4 — GKE Deployment and End-to-End Verification

## 1. Overview

This module provides a reproducible procedure for deploying Checkout Agent v2 (Docker Image v5) to Google Kubernetes Engine (GKE) and verifying its end-to-end functionality.

The verification covers the Checkout Agent's integration with backend microservices, Vertex AI, MongoDB Atlas, and the internal correctness, data consistency, and DU-pair coverage evaluations.

**Deployment and Verification Workflow**

```text
Connect to GKE Cluster
         |
         v
Configure Docker Image
         |
         v
Configure MongoDB & GCP Environment
         |
         v
Start Checkout Agent v2
         |
         v
Configure MongoDB Atlas Network Access
         |
         v
Verify gRPC Server
         |
         v
Start Backend Microservices
         |
         v
Enable Vertex AI
         |
         v
Start Online Boutique Frontend
         |
         v
Route Checkout Traffic to v2
         |
         v
Open Frontend in Browser
         |
         v
Execute End-to-End Checkout
         |
         v
Verify Checkout & Evaluation Logs
         |
         v
Verify MongoDB Persistence
```

**Scope:** Docker Image construction and publishing are documented separately. Cloud Monitoring Dashboard configuration and Canary Traffic Splitting experiments are not included in this module.

## 2. Configuration

| Item | Configuration |
|---|---|
| GCP Project | `coen6313-onlineboutique-2026` |
| GKE Cluster | `online-boutique-cluster` |
| Region | `us-central1` |
| Deployment | `checkoutagent-v2` |
| Docker Image | `checkoutagent-v2:v5` |
| Artifact Registry | `us-central1-docker.pkg.dev` |
| MongoDB Secret | `checkoutagent-mongodb` |
| MongoDB Database | `checkout_agent` |
| MongoDB Collection | `executions` |
| Checkout gRPC Port | `5050` |
| Frontend Port | `80` |

**Prerequisites:** Docker Image v5 has been published to Artifact Registry. The GKE cluster, Checkout Agent Deployment, Kubernetes Service Account, MongoDB Secret, and required IAM permissions have already been created.

All commands below are executed from the project root unless otherwise specified.

## 3. Implementation Steps

### Step 3.1 — Connect to the GKE Cluster

Retrieve the GKE cluster credentials:

```bash
gcloud container clusters get-credentials online-boutique-cluster \
  --region=us-central1 \
  --project=coen6313-onlineboutique-2026
```

Verify the Kubernetes context:

```bash
kubectl config current-context
```

Check the existing Checkout Deployments:

```bash
kubectl get deployments checkoutservice checkoutagent-v2
```

**Expected Result:** The active context points to `online-boutique-cluster`, and both Checkout Deployments are found.

**Screenshot:**

![Step 3.1 — Connect to GKE Cluster](../figures/module-4-gke-deployment-verification/step-3.1-connect-gke-cluster.png)

### Step 3.2 — Configure Checkout Agent v2 Docker Image

Update the GKE Deployment to use the published Docker Image v5:

```bash
kubectl set image deployment/checkoutagent-v2 \
  checkoutagent-v2=us-central1-docker.pkg.dev/coen6313-onlineboutique-2026/checkoutagent-repo/checkoutagent-v2:v5
```

Verify the Deployment Image:

```bash
kubectl get deployment checkoutagent-v2 \
  -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
```

**Expected Result:** The Deployment references `checkoutagent-v2:v5`.

**Screenshot:**

![Step 3.2 — Configure Docker Image](../figures/module-4-gke-deployment-verification/step-3.2-configure-docker-image.png)

### Step 3.3 — Configure MongoDB and GCP Environment Variables

Configure the environment variables required by Checkout Agent v2 in the live GKE Deployment.

The MongoDB connection URI is stored in the existing Kubernetes Secret. It is not embedded in the Docker Image.

**1. Configure MongoDB Secret Reference**

```bash
kubectl set env deployment/checkoutagent-v2 \
  --from=secret/checkoutagent-mongodb \
  --keys=MONGODB_URI
```

**2. Configure Google Cloud Project**

```bash
kubectl set env deployment/checkoutagent-v2 \
  GOOGLE_CLOUD_PROJECT=coen6313-onlineboutique-2026
```

**3. Verify Deployment Environment Configuration**

```bash
kubectl get deployment checkoutagent-v2 \
  -o jsonpath='{range .spec.template.spec.containers[0].env[*]}{.name}{"\n"}{end}'
```

**Expected Result:** The Deployment includes `MONGODB_URI` and `GOOGLE_CLOUD_PROJECT`.

These environment variables will be injected when the Pod starts or is recreated.

**Screenshot:**

![Step 3.3 — Configure MongoDB and GCP Environment](../figures/module-4-gke-deployment-verification/step-3.3-configure-environment.png)

### Step 3.4 — Start Checkout Agent v2

Start one Checkout Agent v2 replica:

```bash
kubectl scale deployment checkoutagent-v2 --replicas=1
```

Wait for the Deployment rollout:

```bash
kubectl rollout status deployment/checkoutagent-v2 --timeout=180s
```

Verify the Pod:

```bash
kubectl get pods -l app=checkoutagent-v2 -o wide
```

Verify the environment variables inside the running container:

```bash
kubectl exec deployment/checkoutagent-v2 -- \
  python -c 'import os; print("MONGODB_URI configured:", bool(os.getenv("MONGODB_URI"))); print("GOOGLE_CLOUD_PROJECT:", os.getenv("GOOGLE_CLOUD_PROJECT"))'
```

**Expected Result:**

```text
MONGODB_URI configured: True
GOOGLE_CLOUD_PROJECT: coen6313-onlineboutique-2026
```

The Checkout Agent Pod should report `1/1 Running`.

**Screenshot:**

![Step 3.4 — Start Checkout Agent v2](../figures/module-4-gke-deployment-verification/step-3.4-start-checkout-agent.png)

### Step 3.5 — Configure MongoDB Atlas Network Access

MongoDB Atlas restricts database connections through its IP Access List. The GKE public egress IP must be permitted before Checkout Agent v2 can access the database.

**1. Retrieve GKE Public Egress IP**

```bash
kubectl exec deployment/checkoutagent-v2 -- \
  python -c 'import urllib.request; print(urllib.request.urlopen("https://api.ipify.org", timeout=10).read().decode())'
```

**2. Configure MongoDB Atlas**

Open MongoDB Atlas and navigate to:

`Security → Network Access → IP Access List → Add IP Address`

Add the observed public egress IP using `/32` CIDR notation.

Example from the verified deployment:

```text
Access List Entry: 35.188.142.149/32
Comment: GKE Checkout Agent v2
```

For temporary verification, configure an expiration period and wait until the new entry becomes `Active`.

**3. Verify MongoDB Connection**

```bash
kubectl exec deployment/checkoutagent-v2 -- \
  python -c 'import os; from pymongo import MongoClient; client = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=10000); print(client.admin.command("ping")); client.close()'
```

**Expected Result:**

```python
{'ok': 1.0}
```

**Screenshots:**

![Step 3.5.1 — Configure Atlas Network Access](../figures/module-4-gke-deployment-verification/step-3.5.1-configure-atlas-network-access.png)

![Step 3.5.2 — Verify MongoDB Connection](../figures/module-4-gke-deployment-verification/step-3.5.2-verify-mongodb-connection.png)

**Note:** GKE public egress IP addresses may change. The example IP is not guaranteed to remain valid for future deployments. A persistent deployment requires a controlled network configuration.

### Step 3.6 — Verify Checkout Agent gRPC Server

Inspect the Checkout Agent v2 startup logs:

```bash
kubectl logs deployment/checkoutagent-v2 \
  --tail=100 \
  --timestamps
```

**Expected Result:**

```text
Checkout Agent v2 gRPC Server running on port 5050
```

This confirms that the Python gRPC Server has started successfully.

**Screenshot:**

![Step 3.6 — Verify gRPC Server](../figures/module-4-gke-deployment-verification/step-3.6-verify-grpc-server.png)

### Step 3.7 — Start Required Backend Microservices

Start the seven backend Deployments required by Checkout Agent v2:

```bash
kubectl scale deployment \
  cartservice \
  redis-cart \
  productcatalogservice \
  currencyservice \
  shippingservice \
  paymentservice \
  emailservice \
  --replicas=1
```

Keep the automated Load Generator disabled:

```bash
kubectl scale deployment loadgenerator --replicas=0
```

Verify the Deployments and Pods:

```bash
kubectl get deployments
kubectl get pods
```

**Expected Result:** All seven required backend Deployments report `1/1 Ready`, while the Load Generator remains at `0/0`.

**Screenshot:**

![Step 3.7 — Start Backend Microservices](../figures/module-4-gke-deployment-verification/step-3.7-start-backend-services.png)

### Step 3.8 — Enable Vertex AI

Enable the Vertex AI API:

```bash
gcloud services enable aiplatform.googleapis.com \
  --project=coen6313-onlineboutique-2026
```

Verify that the API is enabled:

```bash
gcloud services list \
  --enabled \
  --project=coen6313-onlineboutique-2026 \
  --filter="config.name=aiplatform.googleapis.com" \
  --format="table(config.name)"
```

**Expected Result:**

```text
NAME
aiplatform.googleapis.com
```

**Screenshot:**

![Step 3.8 — Enable Vertex AI](../figures/module-4-gke-deployment-verification/step-3.8-enable-vertex-ai.png)

### Step 3.9 — Start Online Boutique Frontend

Start the Frontend and supporting services:

```bash
kubectl scale deployment \
  frontend \
  recommendationservice \
  adservice \
  --replicas=1
```

Wait for the services to become available:

```bash
kubectl rollout status deployment/frontend --timeout=180s
kubectl rollout status deployment/adservice --timeout=180s
kubectl rollout status deployment/recommendationservice --timeout=180s
```

Verify the Deployments:

```bash
kubectl get deployments frontend recommendationservice adservice
```

**Expected Result:** All three Deployments report `1/1 Ready`.

**Screenshot:**

![Step 3.9 — Start Online Boutique Frontend](../figures/module-4-gke-deployment-verification/step-3.9-start-frontend.png)

### Step 3.10 — Route Checkout Traffic to v2

For functional verification, route the original Checkout Service to Checkout Agent v2.

```bash
kubectl patch service checkoutservice \
  -p '{"spec":{"selector":{"app":"checkoutagent-v2"}}}'
```

Verify the Checkout Service Selector:

```bash
kubectl get service checkoutservice \
  -o jsonpath='{.spec.selector}{"\n"}'
```

**Expected Result:**

```text
{"app":"checkoutagent-v2"}
```

The Frontend continues to access `checkoutservice:5050`, but Checkout requests are forwarded to Checkout Agent v2.

**Note:** This configuration routes Checkout traffic to v2 for functional testing. It is not the replica-based Canary Traffic Splitting configuration.

**Screenshot:**

![Step 3.10 — Route Checkout Traffic to v2](../figures/module-4-gke-deployment-verification/step-3.10-route-checkout-to-v2.png)

### Step 3.11 — Open Online Boutique Frontend

Verify the Frontend Service:

```bash
kubectl get service frontend
```

Since the Frontend is exposed through a ClusterIP Service, establish a local Port Forward.

**Terminal 1 — Start Frontend Port Forward**

```bash
kubectl port-forward service/frontend 8080:80
```

Keep this Terminal running.

**Terminal 2 — Open Frontend in Browser**

```bash
open http://localhost:8080
```

**Expected Result:** The Online Boutique homepage displays the available products.

If local port `8080` is occupied, use another available port such as `8081:80`, and open the corresponding browser URL.

**Screenshot:**

![Step 3.11 — Open Online Boutique Frontend](../figures/module-4-gke-deployment-verification/step-3.11-open-frontend.png)

### Step 3.12 — Execute End-to-End Checkout

Perform one controlled Checkout through the Online Boutique Frontend.

1. Select a product and click **Add to Cart**.
2. Open the shopping cart and confirm the product and quantity.
3. Fill in the shipping address and demo payment information.
4. Click **Place Order** once.
5. Verify the Order Confirmation page.

**Verified Example:**

| Item | Value |
|---|---|
| Product | Sunglasses |
| Quantity | 1 |
| Product Cost | $19.99 |
| Shipping Cost | $8.99 |
| Total Paid | $28.98 |

**Expected Result:**

- The page displays `Your order is complete!`.
- An Order ID is generated.
- A Shipping Tracking ID is returned.
- The total amount matches the product and shipping costs.

**Screenshot:**

![Step 3.12 — Successful Checkout](../figures/module-4-gke-deployment-verification/step-3.12-successful-checkout.png)

### Step 3.13 — Verify Checkout and Evaluation Logs

Inspect the Checkout Agent v2 execution logs:

```bash
kubectl logs deployment/checkoutagent-v2 \
  --tail=150 \
  --timestamps
```

The logs should show Gemini decision-making, backend tool execution, and Checkout completion.

**Verified Operations:**

| Operation | Verification |
|---|---|
| `get_cart` | Cart items retrieved |
| `get_product` | Product information retrieved |
| `get_shipping_quote` | Shipping quote calculated |
| `convert_currency` | Product and shipping costs converted |
| Evaluation | Correctness, consistency, and DU coverage evaluated |
| Checkout Completion | `[Checkout] Order completed` |

**Verified Evaluation Results:**

| Evaluation | Result |
|---|---|
| C1–C4 — Correctness Criteria | All True |
| D1–D6 — Data Consistency Criteria | All True |
| Overall Correctness | True |
| Overall Data Consistency | True |
| DU-pair Coverage | 100% (7/7) |

**Expected Result:** The Checkout workflow completes successfully, and the internal evaluation reports passing results.

These results validate the implemented Checkout Agent checks; they do not independently verify external payment settlement or shipping delivery.

**Screenshot:**

![Step 3.13 — Verify Checkout and Evaluation Logs](../figures/module-4-gke-deployment-verification/step-3.13-verify-checkout-evaluation.png)

### Step 3.14 — Verify MongoDB Execution Persistence

Retrieve the `execution_id` from the Checkout Evaluation log.

For the verified successful execution:

```text
f5426e51-f031-4aee-a335-6b058a75188f
```

Query the corresponding MongoDB record:

```bash
kubectl exec deployment/checkoutagent-v2 -- \
  python -c 'import os; from pymongo import MongoClient; c=MongoClient(os.environ["MONGODB_URI"],serverSelectionTimeoutMS=10000); d=c["checkout_agent"]["executions"].find_one({"execution_id":"f5426e51-f031-4aee-a335-6b058a75188f"},{"_id":0,"execution_id":1,"status":1,"checkpoints":1,"invariants":1,"du_coverage":1,"expected_order":1}); print(d if d else "Execution not found"); c.close()'
```

Replace the example `execution_id` with the ID of the current Checkout execution when repeating the verification.

**Expected Result:**

| MongoDB Field | Verification |
|---|---|
| `status` | `COMPLETED` |
| `checkpoints` | All 9 required checkpoints are True |
| `invariants` | All 8 invariants are True |
| `du_coverage` | All 7 DU-pairs are recorded |
| `expected_order` | Expected product, quantity, currency, and shipping cost are stored |

**Screenshot:**

![Step 3.14 — Verify MongoDB Persistence](../figures/module-4-gke-deployment-verification/step-3.14-verify-mongodb-persistence.png)

### Step 3.15 — Optional Manual gRPC Integration Test

This step is optional and is not required for the normal Frontend end-to-end Checkout test.

The manual gRPC client directly submits a `PlaceOrderRequest` to Checkout Agent v2.

**Port Forward Requirements**

| Port Forward | Normal Frontend Test | Manual gRPC Test |
|---|---|---|
| Frontend `8080:80` | Required | Required when preparing the cart through the browser |
| Checkout Agent v2 `5051:5050` | Not Required | Required |
| CartService `7071:7070` | Not Required | Optional, for independent cart verification |

**1. Prepare the Shopping Cart**

Open Online Boutique, add a product to the cart, and do not submit the order.

Retrieve the Frontend session user ID from Chrome Developer Tools:

`Application → Storage → Cookies → shop_session-id`

Export the corresponding user ID in the Terminal:

```bash
read -r -p "Paste User ID: " CHECKOUT_TEST_USER_ID
export CHECKOUT_TEST_USER_ID
```

**2. Optional — Verify CartService Data**

Start the CartService Port Forward in a separate Terminal:

```bash
kubectl port-forward service/cartservice 7071:7070
```

Use the `CartService.GetCart` gRPC method to verify that the test user's cart contains at least one valid product.

The complete Python verification command is documented in `src/checkoutagent/tests/test_client.py`.

**3. Start Checkout Agent v2 Port Forward**

In a separate Terminal:

```bash
kubectl port-forward service/checkoutagent-v2 5051:5050
```

**4. Execute the Manual gRPC Test**

Run from the project root:

```bash
PYTHONPATH=src/checkoutagent:src/checkoutagent/genproto \
CHECKOUT_GRPC_TARGET=localhost:5051 \
CHECKOUT_GRPC_TIMEOUT=120 \
python src/checkoutagent/tests/test_client.py
```

The `CHECKOUT_TEST_USER_ID` environment variable must already be exported in the same Terminal.

**Expected Result:**

```text
Order ID: <generated-order-id>
Tracking ID: <generated-tracking-id>
```

**Screenshot:**

![Step 3.15 — Manual gRPC Integration Test](../figures/module-4-gke-deployment-verification/step-3.15-manual-grpc-test.png)

**Note:** The test can trigger payment, shipping, MongoDB writes, and cart clearing. Do not repeat a failed or timed-out request without inspecting the execution logs.

## 4. Completion and Environment Cleanup

After verification, restore the original Checkout routing and release unnecessary application resources.

### Step 4.1 — Restore Checkout Service Routing

Restore the original Checkout v1 Service Selector:

```bash
kubectl patch service checkoutservice \
  -p '{"spec":{"selector":{"app":"checkoutservice"}}}'
```

Verify:

```bash
kubectl get service checkoutservice \
  -o jsonpath='{.spec.selector}{"\n"}'
```

**Expected Result:**

```text
{"app":"checkoutservice"}
```

**Screenshot:**

![Step 4.1 — Restore Checkout Service Routing](../figures/module-4-gke-deployment-verification/step-4.1-restore-checkout-routing.png)

### Step 4.2 — Stop Local Port Forwarding

Stop active Port Forwarding sessions by pressing **Ctrl+C** in their respective Terminals.

| Service | Local Port | Usage |
|---|---|---|
| Frontend | 8080 | Normal Frontend Checkout Test |
| Checkout Agent v2 | 5051 | Optional Manual gRPC Test |
| CartService | 7071 | Optional CartService Verification |

**Expected Result:** The Port Forwarding processes terminate, and their local listening ports are released.

**Screenshot:**

![Step 4.2 — Stop Port Forwarding](../figures/module-4-gke-deployment-verification/step-4.2-stop-port-forwarding.png)

### Step 4.3 — Stop GKE Application Deployments

Scale all application Deployments to zero:

```bash
kubectl scale deployment --all --replicas=0
```

Verify:

```bash
kubectl get deployments
```

**Expected Result:** All Deployments eventually report `0/0 Ready`.

**Screenshot:**

![Step 4.3 — Stop GKE Deployments](../figures/module-4-gke-deployment-verification/step-4.3-stop-gke-deployments.png)

### Step 4.4 — Disable Vertex AI

Disable Vertex AI after completing all Gemini-dependent tests:

```bash
gcloud services disable aiplatform.googleapis.com \
  --project=coen6313-onlineboutique-2026
```

Verify:

```bash
gcloud services list \
  --enabled \
  --project=coen6313-onlineboutique-2026 \
  --filter="config.name=aiplatform.googleapis.com" \
  --format="table(config.name)"
```

**Expected Result:** `aiplatform.googleapis.com` is no longer listed as enabled.

**Screenshot:**

![Step 4.4 — Disable Vertex AI](../figures/module-4-gke-deployment-verification/step-4.4-disable-vertex-ai.png)

**Cost and Resource Notes:**

- Keep the Load Generator disabled during manual testing.
- Vertex AI model inference can incur usage-based charges.
- Scaling Deployments to zero does not delete the GKE cluster.
- Existing Docker Images, Kubernetes Secrets, IAM permissions, and MongoDB execution records remain available.
- Cloud Monitoring can be configured separately without keeping the Checkout application Pods running.