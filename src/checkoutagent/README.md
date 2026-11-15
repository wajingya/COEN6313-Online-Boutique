# Checkout Agent v2

## 1. Overview

This module implements the AI Agent version (v2) of the original Google Online Boutique Checkout Service.

The agent uses **Gemini 2.5 Flash** for decision-making and Python tools to interact with existing backend microservices through gRPC.

Both Checkout v1 and Checkout v2 expose the same gRPC API, while MongoDB is used to store the execution state of Checkout Agent v2.

### 1.1 Technologies & Techniques

| Technology / Technique | Purpose |
|---|---|
| Python 3.14 | Implementation language for Checkout Agent v2. |
| gRPC | Communication with existing Online Boutique microservices. |
| Protocol Buffers (Protobuf) | Define and preserve the original Checkout Service API. |
| Gemini 2.5 Flash | LLM-based decision-making and tool selection. |
| Function Calling | Enable the LLM to select Python tools and generate arguments. |
| MongoDB | Store execution status and business checkpoints. |
| PyMongo | Python driver for MongoDB operations. |
| Docker | Containerize Checkout Agent v2. |
| GKE Autopilot | Deploy and run Checkout Agent v2 on Google Cloud. |
| Kubernetes | Manage containerized services and deployments. |

**Development Approach:** LLM-driven tool selection, Python-based execution and validation, and MongoDB checkpoint persistence.

### 1.2 Model Selection Note

**Original Model:** Gemini 2.5 Flash  
**Current Model:** Gemini 3.8 Flash  
**Platform:** Google Cloud Vertex AI

The original Gemini 2.5 Flash model returned `404 NOT_FOUND` when accessed through Vertex AI using both `us-central1` and `global` endpoints.

Therefore, the model was replaced with Gemini 3.8 Flash, which was successfully tested through Vertex AI using Application Default Credentials (ADC).

The successful test also verified model response generation and token usage tracking.

**Note:** The exact cause of the Gemini 2.5 Flash access failure was not conclusively determined.

## 2. Architecture


### 2.1 Original Checkout Service v1 Workflow

The original Checkout Service v1 is implemented in Go and follows a predefined execution workflow. It coordinates existing backend microservices through gRPC to process orders, including cart retrieval, product lookup, currency conversion, payment processing, shipping, and order confirmation.

![Checkout Service v1 Execution Workflow](figures/checkout-v1-workflow.png)

### 2.2 Checkout Agent v2 Internal Workflow

The implementation follows the six-stage workflow illustrated in **Figure 2 — Checkout Agent v2 Internal Workflow**.

![Figure 2 — Checkout Agent v2 Internal Workflow](<../../project-documentation/figures/Figure 2 — Checkout Agent v2 Internal Workflow.png>)


## 3. Project Structure

```text
src/
└── checkoutservice-v2/
    ├── server.py       # gRPC Entry Point
    ├── agent.py        # LLM Decision Loop
    ├── tools.py        # Backend gRPC Tools
    ├── state.py        # Execution State Management
    ├── database.py     # MongoDB Operations
    ├── config.py       # Configuration
    ├── genproto/       # Generated gRPC Code
    └── tests/          # Unit / Integration Tests
```

## 4. Component Responsibilities

| File | Responsibility |
|---|---|
| `server.py` | Receives `PlaceOrderRequest` and returns `PlaceOrderResponse` through gRPC. |
| `agent.py` | Manages Gemini Function Calling, tool dispatching, and the decision loop. |
| `tools.py` | Implements Python tools that invoke existing backend gRPC services. |
| `state.py` | Defines and manages the agent execution state and status transitions. |
| `database.py` | Handles MongoDB connections and execution state persistence. |
| `config.py` | Manages environment variables and service configuration. |
| `genproto/` | Contains Python gRPC code generated from the original Protobuf definitions. |
| `tests/` | Contains unit and integration tests for Checkout Agent v2. |

## 5. Execution State Workflow

```text

PlaceOrderRequest (gRPC)
       |
       v
Initialize In-Memory Execution State
Status = STARTED
       |
       v
Gemini → Select get_cart()
       |
       v
Python → Execute get_cart()
       |
       v
Gemini → Select get_product()
       |
       v
Python → Execute get_product()
       |
       v
Gemini → Select convert_currency()
       |
       v
Python → Convert Product Prices
       |
       v
Gemini → Select get_shipping_quote()
       |
       v
Python → Execute get_shipping_quote()
       |
       v
Gemini → Select convert_currency()
       |
       v
Python → Convert Shipping Cost
       |
       v
Gemini → End Decision Loop
       |
       v
Python → Validate Tool Results
       |
       v
Python → Calculate Order Total
       |
       v
Python → Simulated PaymentService.Charge()
       |
       v
Python → Simulated ShippingService.ShipOrder()
       |
       v
Python → Build OrderResult
       |
       v
Return PlaceOrderResponse (gRPC)
```

## 6. Checkpoints Chain

```text
PlaceOrderRequest
       │
       ▼
MongoDB: STARTED
       │
       ▼
Gemini Decision Loop
       │
       ├── Get Cart ──────────► CART_VALID
       │
       ├── Calculate Shipping ► SHIPPING_VALID
       │
       ├── Charge Payment ────► PAYMENT_CONFIRMED
       │
       ├── Arrange Shipping ──► SHIPMENT_CONFIRMED
       │
       └── Other Required Operations
       │
       ▼
Python Final Validation
       │
       ├── All required checks passed
       │          ▼
       │    MongoDB: COMPLETED
       │
       └── Required check failed
                  ▼
            MongoDB: FAILED
```

## 7. Checkpoint Design

### 7.1 Required Checkpoints

| Checkpoint | Corresponding Operation | Required |
|---|---|---|
| `CART_RETRIEVED` | Get Cart | Yes |
| `PRODUCTS_RETRIEVED` | Get Product Details | Yes |
| `PRODUCT_PRICES_CONVERTED` | Convert Product Prices | Yes |
| `SHIPPING_QUOTED` | Get Shipping Quote | Yes |
| `SHIPPING_COST_CONVERTED` | Convert Shipping Cost | Yes |
| `TOTAL_CALCULATED` | Calculate Total | Yes |
| `PAYMENT_CONFIRMED` | Charge Payment | Yes |
| `SHIPMENT_CONFIRMED` | Ship Order | Yes |
| `ORDER_RESULT_VALID` | Validate OrderResult | Yes |
| `CART_CLEARED` | Empty Cart | No |
| `EMAIL_SENT` | Send Confirmation Email | No |

**Completion Rule:** All nine required checkpoints must pass to mark the execution as `COMPLETED`. Non-blocking checkpoints do not affect the final execution status.

## 8. Agent Tool Design

| Agent Tool | Backend gRPC Method | Related Checkpoint |
|---|---|---|
| `get_cart()` | `CartService.GetCart` | `CART_RETRIEVED` |
| `get_product()` | `ProductCatalogService.GetProduct` | `PRODUCTS_RETRIEVED` |
| `convert_currency()` | `CurrencyService.Convert` | `PRODUCT_PRICES_CONVERTED`, `SHIPPING_COST_CONVERTED` |
| `get_shipping_quote()` | `ShippingService.GetQuote` | `SHIPPING_QUOTED` |
| `charge_payment()` | `PaymentService.Charge` | `PAYMENT_CONFIRMED` |
| `ship_order()` | `ShippingService.ShipOrder` | `SHIPMENT_CONFIRMED` |
| `empty_cart()` | `CartService.EmptyCart` | `CART_CLEARED` |
| `send_confirmation()` | `EmailService.SendOrderConfirmation` | `EMAIL_SENT` |

**Internal Python Functions:** `calculate_total()`, `validate_order_result()`, `update_checkpoint()`.

## 9. MongoDB Schema Design

**Database:** `checkout_agent`  
**Collection:** `executions`

```json
{
  "execution_id": "exec-001",
  "status": "STARTED",
  "checkpoints": {
    "CART_RETRIEVED": false,
    "PRODUCTS_RETRIEVED": false,
    "PRODUCT_PRICES_CONVERTED": false,
    "SHIPPING_QUOTED": false,
    "SHIPPING_COST_CONVERTED": false,
    "TOTAL_CALCULATED": false,
    "PAYMENT_CONFIRMED": false,
    "SHIPMENT_CONFIRMED": false,
    "ORDER_RESULT_VALID": false,
    "CART_CLEARED": false,
    "EMAIL_SENT": false
  }
}
```

**Execution Status:** `STARTED` / `COMPLETED` / `FAILED`

Checkpoints are updated by Python after validating tool execution results. A `false` value means the checkpoint has not been confirmed successful.


# Demo Runbook

## Step 1 — Connect to the GKE Cluster

Retrieve the cluster credentials:

```bash
gcloud container clusters get-credentials online-boutique-cluster \
  --region=us-central1 \
  --project=coen6313-onlineboutique-2026
```

Verify the Kubernetes context and cluster:

```bash
kubectl config current-context
kubectl get nodes
```

## Step 2 — Enable Vertex AI API

Enable Vertex AI before starting Checkout Agent v2:

```bash
gcloud services enable aiplatform.googleapis.com \
  --project=coen6313-onlineboutique-2026
```

Verify that the API is enabled:

```bash
gcloud services list \
  --enabled \
  --project=coen6313-onlineboutique-2026 \
  --filter="config.name=aiplatform.googleapis.com"
```

Expected: `aiplatform.googleapis.com` appears in the results.

## Step 3 — Start Online Boutique Microservices

Restore the original microservices, including Checkout Service v1 and Checkout Agent v2.

```bash
kubectl scale deployment --all --replicas=1
```

Keep the Load Generator disabled to avoid unnecessary automated Checkout requests and Gemini API costs:

```bash
kubectl scale deployment loadgenerator --replicas=0
```

Verify the deployments:

```bash
kubectl get deployments
kubectl get pods
```

Expected: Application deployments show `1/1 Running`, while `loadgenerator` remains at `0/0`.

**Note:** This assumes the deployments already exist and were previously scaled to zero. It does not create missing deployments or restore their original replica counts if they were not one.

## Step 4 — Verify Checkout Agent v2

Check the Checkout v2 Deployment:

```bash
kubectl rollout status deployment/checkoutagent-v2
kubectl get pods -l app=checkoutagent-v2
```

Verify the deployed Docker Image:

```bash
kubectl get deployment checkoutagent-v2 \
  -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
```

Expected Image:

```text
us-central1-docker.pkg.dev/coen6313-onlineboutique-2026/checkoutagent-repo/checkoutagent-v2:v4
```

## Step 5 — Switch Checkout Traffic

Check the current Service Selector:

```bash
kubectl get service checkoutservice \
  -o jsonpath='{.spec.selector}{"\n"}'
```

Switch to Checkout v2:

```bash
kubectl patch service checkoutservice \
  -p '{"spec":{"selector":{"app":"checkoutagent-v2"}}}'
```

Switch back to Checkout v1:

```bash
kubectl patch service checkoutservice \
  -p '{"spec":{"selector":{"app":"checkoutservice"}}}'
```

Verify the selected backend:

```bash
kubectl get endpointslice \
  -l kubernetes.io/service-name=checkoutservice \
  -o wide

kubectl get pods -l app=checkoutagent-v2 -o wide
```

When v2 is selected, the Checkout Service Endpoint should correspond to the v2 Pod.

## Step 6 — Open the Online Boutique Frontend

Find the frontend's external IP:

```bash
kubectl get services frontend frontend-external
```

Open the external IP in a browser and perform a Checkout test.

Expected:

- Order confirmation page appears.
- Order ID is generated.
- Shipping Tracking ID is returned.
- Checkout Agent v2 successfully processes the order.

Only submit one test order at a time. Avoid unnecessary Gemini API usage.

## Step 7 — Inspect Checkout Agent v2 Logs

```bash
kubectl logs deployment/checkoutagent-v2 \
  --tail=100 \
  --timestamps
```

For live debugging:

```bash
kubectl logs -f deployment/checkoutagent-v2 \
  --timestamps
```

If Python output is buffered, the Deployment can be configured with `PYTHONUNBUFFERED=1`. This configuration was already applied during the current deployment.

## Step 8 — Stop All Microservices

Restore the Checkout Service Selector to v1 before shutting down:

```bash
kubectl patch service checkoutservice \
  -p '{"spec":{"selector":{"app":"checkoutservice"}}}'
```

Stop all deployments without deleting them:

```bash
kubectl scale deployment --all --replicas=0
```

Verify:

```bash
kubectl get deployments
kubectl get pods
```

Expected: All deployments show `0/0`, and no application Pods remain.

## Step 9 — Disable Vertex AI API

Disable Vertex AI to prevent further model calls through this project's API:

```bash
gcloud services disable aiplatform.googleapis.com \
  --project=coen6313-onlineboutique-2026
```

Verify:

```bash
gcloud services list \
  --enabled \
  --project=coen6313-onlineboutique-2026 \
  --filter="config.name=aiplatform.googleapis.com"
```

Expected:

```text
Listed 0 items.
```

## Step 10 — Close Local Connections

Stop any running `kubectl port-forward` or `kubectl logs -f` commands using `Ctrl+C`.

Do not delete the GKE Cluster or Artifact Registry Repository.

### Important Cost Notes

- The Load Generator should remain disabled during manual testing.
- Vertex AI must be enabled before Gemini-based Checkout testing and disabled after testing.
- Scaling Kubernetes deployments to zero stops their application Pods but does not delete the Cluster.
- A retained GKE Autopilot Cluster and other Google Cloud resources may still incur charges.
- Disabling Vertex AI prevents new calls through that API but does not cancel previously incurred charges.
- Existing IAM permissions and Docker Images are preserved for future deployments.

