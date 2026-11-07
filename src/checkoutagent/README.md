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
## Step 1 - Connect and Confirm the GKE Cluster

Retrieve GKE cluster credentials and configure the local `kubectl` connection.
```text
gcloud container clusters get-credentials online-boutique-cluster \
  --region=us-central1 \
  --project=coen6313-onlineboutique
```

Display the currently selected Kubernetes context.
```text
kubectl config current-context
```

List the cluster nodes and check their status.
```text
kubectl get nodes
```

Expected: The context references online-boutique-cluster; nodes are Ready.

## Step 2 - Check the status of v1 and v2

List the Checkout v1 and v2 deployments and check their status.
```text
kubectl get deployments checkoutservice checkoutagent-v2
```

List Checkout v1 Pods and check their status.
```text
kubectl get pods -l app=checkoutservice
```

List Checkout v2 Pods and check their status.
```text
kubectl get pods -l app=checkoutagent-v2
```

Expected: Both deployments have ready replicas; v2 shows 1/1 Running and exposes port 5050.

## Step 3 - Check the currently active checkout version

```text
kubectl get service checkoutservice \
  -o jsonpath='{.spec.selector}{"\n"}'
```

- {"app":"checkoutservice"} → v1
- {"app":"checkoutagent-v2"} → v2

## Step 4 - Switch checkout traffic

Switch to v1:
```text
kubectl patch service checkoutservice \
  -p '{"spec":{"selector":{"app":"checkoutagent-v1"}}}'
```

Switch to v2:
```text
kubectl patch service checkoutservice \
  -p '{"spec":{"selector":{"app":"checkoutagent-v2"}}}'
```

Verify the current Endpoint
```text
kubectl get endpointslice \
  -l kubernetes.io/service-name=checkoutservice \
  -o wide
```

```text
kubectl get pods -l app=checkoutagent-v2 -o wide
```

## Step 5 - Open the Online Boutique frontend
```text
kubectl get services frontend frontend-external
```

