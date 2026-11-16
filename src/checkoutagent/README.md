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


### 2.3 Canary Traffic Splitting Architecture

Canary Traffic Splitting is implemented using **Kubernetes Pod Labels, Service Selectors, and Deployment Replica Ratios**.

Checkout v1 and Checkout v2 retain independent Deployments, while sharing the same Checkout Service endpoint (`checkoutservice:5050`).

**Traffic Routing Architecture**

```text
              Online Boutique Frontend
                         |
                         v
               Service: checkoutservice
               selector: checkout-route=shared
                         |
                 +-------+-------+
                 |               |
                 v               v
           Checkout v1      Checkout v2
           Deployment       Deployment
                 |               |
                 v               v
           Pod Label:       Pod Label:
           app=checkoutservice
                            app=checkoutagent-v2

           Both versions:
           checkout-route=shared
```

**Implementation:**

1. **Shared Pod Label:** Both Checkout v1 and v2 Pods are assigned `checkout-route: shared`.
2. **Shared Service Selector:** The original `checkoutservice` Service selects Pods with the shared label, allowing both versions to receive Checkout traffic.
3. **Independent Deployments:** Each version retains its original `app` label and Deployment Selector for independent scaling.
4. **Replica-Based Traffic Splitting:** Adjusting the number of v1 and v2 Pod replicas approximates the target Canary traffic distribution.

**Planned Canary Stages**

| Stage | v1 Replicas | v2 Replicas | Target v2 Traffic |
|---|---:|---:|---:|
| Stage 1 | 9 | 1 | 10% |
| Stage 2 | 3 | 1 | 25% |
| Stage 3 | 1 | 1 | 50% |
| Full Promotion | 0 | 1 | 100% |
| Rollback | 1 | 0 | 0% |

**Limitation:** Replica ratios represent target backend proportions, not guaranteed per-request traffic percentages. Kubernetes Service routing and gRPC connection reuse may cause actual traffic distribution to differ from the target. Actual v1/v2 request distribution will be measured during Canary experiments.


## 3. Project Structure

```text
src/
└── checkoutagent/
    ├── server.py          # gRPC Server Entry Point
    ├── checkout.py        # Checkout Workflow and Validation
    ├── agent.py           # Gemini Decision Loop
    ├── tools.py           # Backend gRPC Tools
    ├── state.py           # Execution State, Invariants, and DU Coverage
    ├── database.py        # MongoDB Persistence
    ├── genproto/          # Generated Protobuf and gRPC Code
    ├── tests/             # Unit, Mock, and Integration Tests
    ├── figures/           # Workflow Diagrams
    ├── Dockerfile         # Docker Image Configuration
    ├── requirements.txt   # Python Dependencies
    ├── .dockerignore      # Docker Build Exclusions
    ├── .env               # Local Environment Configuration (Git-Ignored)
    └── README.md          # Project Documentation
```

## 4. Component Responsibilities

| File / Directory | Responsibility |
|---|---|
| `server.py` | Exposes the original Checkout gRPC API and handles incoming requests. |
| `checkout.py` | Orchestrates the Checkout workflow, validates business invariants, and records execution progress. |
| `agent.py` | Manages Gemini-based decision-making, Function Calling, and tool dispatching. |
| `tools.py` | Implements Python tools for interacting with backend microservices through gRPC. |
| `state.py` | Manages in-memory execution state, checkpoint flags, invariant results, and DU-pair coverage. |
| `database.py` | Handles MongoDB connections and persistence of execution status, checkpoints, invariants, and DU coverage. |
| `genproto/` | Contains generated Python Protobuf messages and gRPC service interfaces. |
| `tests/` | Contains unit, mock-based, and integration tests (see Section 11). |
| `figures/` | Stores workflow diagrams used in the documentation. |
| `Dockerfile` | Defines the container image for Checkout Agent v2. |
| `requirements.txt` | Specifies Python package dependencies. |
| `.dockerignore` | Excludes unnecessary files from the Docker build context. |
| `.env` | Stores local environment variables, including the MongoDB connection URI. |
| `README.md` | Documents the architecture, implementation, deployment, and testing procedures. |

**Configuration:** Local development loads `.env` without overriding existing environment variables. GitHub Actions and GKE can provide `MONGODB_URI` through their respective secret-management mechanisms.


-------
## 5. Agent Tool Design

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

-------

## 6. Execution State Workflow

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

-------


## 7. Execution Reliability, Invariant Validation, and Data-Flow Coverage

### WP1 — Execution State Persistence and Checkpoint Monitoring

WP1 implements checkpoint-based execution monitoring and MongoDB persistence to track Checkout Agent v2 throughout the order-processing workflow.

#### 7.1 Checkpoint-Based Execution Flow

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

#### 7.2 Checkpoint Classification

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

#### 7.3 Execution Status Criteria

| Status | Criteria | MongoDB Operation |
|---|---|---|
| `STARTED` | A new Checkout execution is initialized after receiving a `PlaceOrderRequest`. | `create_execution()` inserts a new execution record with all 11 checkpoints initialized to `False`. |
| `COMPLETED` | All nine required checkpoints are `True`, and the required Checkout workflow completes without an exception. | `update_execution()` persists `COMPLETED`, invariant results, and DU coverage. |
| `FAILED` | An exception occurs during the required Checkout workflow, including validation failures, payment/shipping failures, or incomplete required checkpoints. | `update_execution()` attempts to persist `FAILED`, the error message, and available invariant/DU coverage results. |

**Additional Rules:**

- Checkpoints are marked `True` only after the corresponding operation or validation succeeds.
- A checkpoint remaining `False` does not independently trigger `FAILED`; failure is determined by the required workflow and its validation checks.
- `CART_CLEARED` and `EMAIL_SENT` are non-blocking checkpoints. Their failures do not change an already `COMPLETED` execution to `FAILED`.
- If MongoDB failure persistence itself fails, the original Checkout exception is preserved.


-------
### WP2 — Business Invariant Validation

WP2 introduces eight business invariants to validate data consistency, payment safety, and order correctness throughout the Checkout Agent v2 workflow.

#### 7.4 Business Invariant Definitions

| ID | Invariant | Validation Criteria |
|---|---|---|
| `INV-01` | Cart User Consistency | The user ID in the cart retrieval arguments must match the original Checkout request. |
| `INV-02` | Shipping Address Consistency | The shipping quote address must match the address in the original Checkout request. |
| `INV-03` | Shipping Item Consistency | Product IDs and quantities in the shipping quote must match the retrieved cart items. |
| `INV-04` | Product Currency Consistency | Every product must have exactly one matching price conversion into the requested currency. |
| `INV-05` | Order Total Validation | The order total must be calculated by Python using validated product prices, quantities, and shipping cost in a consistent currency. |
| `INV-06` | Payment Amount Consistency | The payment amount must originate from the validated Python-calculated order total. |
| `INV-07` | Duplicate Payment Prevention | Payment must not be attempted if a previous payment attempt has already been recorded in the execution state. |
| `INV-08` | Shipping Tracking ID Validation | The shipping response must provide a non-empty tracking ID before constructing the final order result. |

#### 7.5 Invariant Evaluation and Persistence

| Result | Criteria | Execution Behavior |
|---|---|---|
| `True` | The corresponding invariant validation passes. | Record the successful invariant result and continue the Checkout workflow. |
| `False` | The corresponding invariant validation fails. | Record the failed invariant result and raise an exception to stop the required workflow. |
| Not Evaluated | The execution has not reached the corresponding validation, or fails before its result is recorded. | Leave the invariant absent from the results dictionary. |

**Implementation Rules:**

- Invariants are evaluated by deterministic Python logic rather than relying on Gemini's judgment.
- `record_invariant()` stores each evaluated result in `state["invariants"]`.
- Invariant failures interrupt the required Checkout workflow and trigger WP1's `FAILED` handling.
- On successful Checkout completion, all eight invariant results are persisted to MongoDB.
- On failure, the available invariant results are preserved and MongoDB persistence is attempted.
- Invariants that have not been evaluated are not automatically classified as `False`.

#### 7.6 Relationship Between WP1 and WP2

| WP1 — Checkpoint Monitoring | WP2 — Invariant Validation |
|---|---|
| Tracks execution progress and completion status. | Validates data consistency and business constraints. |
| Stores 11 checkpoint flags. | Stores up to 8 evaluated invariant results. |
| Uses `STARTED`, `COMPLETED`, and `FAILED`. | Uses `True`, `False`, or an absent result for each invariant. |
| Determines completion using 9 required checkpoints. | Prevents invalid execution from progressing to later operations. |

**Persistence:** Both checkpoint results and invariant evaluations are associated with the same `execution_id` in the MongoDB `checkout_agent.executions` collection.

--------
### WP3 — Definition–Use Pair Coverage Instrumentation

WP3 introduces data-flow coverage instrumentation to track predefined Definition–Use (DU) pairs during Checkout Agent v2 execution. The collected coverage information is persisted in MongoDB for subsequent testing and analysis.

#### 7.6 Definition–Use Pair Design

| DU ID | Variable | Definition | Use | Type |
|---|---|---|---|---|
| `DU-01` | `user_id` | Extracted from `request.user_id`. | Passed to `run_decision_loop()`. | c-use |
| `DU-02` | `address` | Constructed from the original Checkout request. | Passed to `run_decision_loop()`. | c-use |
| `DU-03` | `cart_items` | Retrieved from the cart tool result. | Used in shipping item comparison. | c-use |
| `DU-04` | `state["total"]` | Set by Python total calculation. | Assigned as the payment amount. | c-use |
| `DU-05` | `state["total_validated"]` | Set to `True` after successful total validation. | Evaluated in the total validation condition. | p-use |
| `DU-06` | `payment_result` | Returned by `charge_payment()`. | Used to extract the transaction ID. | c-use |
| `DU-07` | `shipping_result` | Returned by `ship_order()`. | Used to extract the tracking ID. | c-use |

**Coverage Target:** Seven predefined DU-pairs across request processing, order validation, payment, and shipping.

#### 7.7 Coverage Recording and Persistence

| Operation | Implementation |
|---|---|
| Initialize | `state["du_coverage"] = []` |
| Record | `record_du(state, du_id)` |
| Prevent Duplicates | Each DU ID is recorded at most once per execution. |
| Early Coverage | DU-01 and DU-02 are temporarily recorded before the Agent returns its execution state. |
| Successful Execution | Persist the recorded DU IDs to MongoDB when Checkout reaches `COMPLETED`. |
| Failed Execution | Attempt to persist available DU IDs when Checkout raises an exception. |

**Implementation Rules:**

- DU coverage is recorded through explicit instrumentation in `checkout.py`.
- A DU ID is recorded when execution reaches its designated instrumentation point.
- Coverage is maintained separately for each Checkout execution.
- Early coverage is merged into the returned execution state to preserve DU-01 and DU-02.
- Coverage records are persisted in the `du_coverage` field of the MongoDB execution document.

#### 7.8 Coverage Calculation

DU-pair coverage is calculated as:

\[
\text{DU Coverage} = \frac{\text{Number of Covered DU-pairs}}{\text{Total Defined DU-pairs}} \times 100\%
\]

For the current implementation:

\[
\text{DU Coverage} = \frac{|\text{du\_coverage}|}{7} \times 100\%
\]

**Coverage Criteria:**

| Execution Scenario | Expected Covered DU-pairs | Coverage |
|---|---|---|
| Successful Checkout | DU-01 to DU-07 | 7/7 (100%) |
| Gemini Decision Loop Failure | DU-01, DU-02 | 2/7 (28.57%) |
| Payment Service Failure | DU-01 to DU-05 | 5/7 (71.43%) |
| Shipping Service Failure | DU-01 to DU-06 | 6/7 (85.71%) |
| Missing Shipping Tracking ID | DU-01 to DU-07 | 7/7 (100%) |

**Note:** DU coverage measures execution-path coverage, not Checkout correctness. A failed Checkout may still achieve high DU coverage if the failure occurs late in the workflow.

------

### 8.1 Correctness and Data Consistency Evaluation Criteria

#### 8.1.1 Data Extraction from MongoDB

The evaluation uses execution records stored in the MongoDB `checkout_agent.executions` collection.

| Work Package | MongoDB Field | Evaluation Purpose |
|---|---|---|
| WP1 | `status` | Determine whether the Checkout execution completed successfully. |
| WP1 | `checkpoints` | Verify the completion of all 9 required checkpoints. |
| WP2 | `invariants` | Evaluate the 8 business invariants. |
| WP3 | `du_coverage` | Measure the coverage of 7 predefined Definition–Use pairs. |

**Note:** DU-pair coverage is a supporting execution-path metric and is not used as a direct correctness criterion.

#### 8.1.2 Correctness Evaluation Criteria

| Criterion | Pass Condition |
|---|---|
| C1 — Execution Status | `status == "COMPLETED"` |
| C2 — Required Checkpoints | All 9 required checkpoints are `True`. |
| C3 — Business Invariants | All 8 business invariants (`INV-01`–`INV-08`) are `True`. |
| C4 — Response Validation | The gRPC response conforms to the Protobuf schema, and the Order ID, Tracking ID, items, and monetary values satisfy the predefined business rules. |

**Correctness Decision:**

$$
\text{Correct} = C1 \land C2 \land C3 \land C4
$$

A Checkout execution is considered correct only when all four criteria are satisfied.

**C4 — Final gRPC Response Validation**

C4 validates only the final `PlaceOrderResponse` returned by Checkout Agent v2. It does not independently validate intermediate gRPC responses from Cart, Product Catalog, Currency, Payment, or Shipping Services. Those intermediate operations are assessed through the recorded checkpoints and business invariants.

The final response is validated against the original `PlaceOrderRequest` and the `expected_order` snapshot stored in MongoDB for the same execution.

| Criterion | Validation Target | Pass Condition |
|---|---|---|
| R1 — Response Structure | `PlaceOrderResponse.order` | The response is a valid `PlaceOrderResponse` containing an `OrderResult`. |
| R2 — Order ID | `order.order_id` | The final Order ID is non-empty. |
| R3 — Tracking ID | `order.shipping_tracking_id` | The final Shipping Tracking ID is non-empty. |
| R4 — Order Information | `order.shipping_address`, `order.items` | The shipping address matches the original request; product IDs and quantities match the expected order without duplicates. |
| R5 — Monetary Consistency | `order.items[].cost`, `order.shipping_cost` | Product costs and shipping cost match the expected order snapshot and use the expected currency. |

**C4 Decision:** C4 passes only when all five response validation criteria (R1–R5) are satisfied. If the original request or expected order snapshot is unavailable, C4 is marked as Not Evaluated (`None`) rather than automatically passing.


#### 8.1.3 Data Consistency Evaluation Criteria

| Criterion | MongoDB Evidence | Pass Condition |
|---|---|---|
| D1 — User Consistency | `INV-01` | Cart User ID matches the original Checkout Request User ID. |
| D2 — Address Consistency | `INV-02` | Shipping Address matches the original Checkout Request Address. |
| D3 — Item Consistency | `INV-03` | Shipping Items and quantities match the retrieved Cart Items. |
| D4 — Currency Consistency | `INV-04`, `INV-05` | Product prices and the calculated order total use the validated currency, with correct total calculation. |
| D5 — Payment Consistency | `INV-06`, `INV-07` | Payment uses the validated order total, and duplicate payment attempts are prevented. |
| D6 — Shipping Consistency | `INV-08` | Shipping returns a non-empty Tracking ID. |

**Data Consistency Decision:**

$$
\text{Consistent} = D1 \land D2 \land D3 \land D4 \land D5 \land D6
$$

A Checkout execution passes the implemented data consistency checks only when all eight invariants are `True`.

#### 8.1.4 Evaluation Metrics

**Percentage of Correct Responses:**

$$
\text{Correctness Rate} =
\frac{\text{Number of Requests Satisfying C1--C4}}
{\text{Total Evaluated Requests}}
\times 100\%
$$

**Percentage of Data-Consistent Executions:**

$$
\text{Data Consistency Rate} =
\frac{\text{Number of Requests Satisfying D1--D6}}
{\text{Total Evaluated Requests}}
\times 100\%
$$

Failed requests and executions with missing required validation results are not counted as passing. Missing or unevaluated invariants should be distinguished from explicitly failed invariants during result analysis.

**Evaluation Scope:** C1–C3 and D1–D6 use MongoDB execution records. C4 validates the final `PlaceOrderResponse` against the original `PlaceOrderRequest` and the `expected_order` snapshot stored in MongoDB. The evaluation is invoked internally after a successful Checkout execution, without modifying the original gRPC API. The current invariants validate Checkout Agent's internal data consistency; they do not independently verify external Payment or Shipping service state.

------

## 9. MongoDB Schema Design

**Database:** `checkout_agent`  
**Collection:** `executions`

Each Checkout execution is stored as a MongoDB document identified by a unique `execution_id`. The document contains execution status, checkpoints, business invariant results, and DU-pair coverage.

### 9.1 Execution Document Schema

```json
{
  "execution_id": "exec-001",
  "user_id": "demo-user-001",
  "status": "COMPLETED",
  "checkpoints": {
    "CART_RETRIEVED": true,
    "PRODUCTS_RETRIEVED": true,
    "PRODUCT_PRICES_CONVERTED": true,
    "SHIPPING_QUOTED": true,
    "SHIPPING_COST_CONVERTED": true,
    "TOTAL_CALCULATED": true,
    "PAYMENT_CONFIRMED": true,
    "SHIPMENT_CONFIRMED": true,
    "ORDER_RESULT_VALID": true,
    "CART_CLEARED": false,
    "EMAIL_SENT": false
  },
  "invariants": {
    "INV-01": true,
    "INV-02": true,
    "INV-03": true,
    "INV-04": true,
    "INV-05": true,
    "INV-06": true,
    "INV-07": true,
    "INV-08": true
  },
  "du_coverage": [
    "DU-01",
    "DU-02",
    "DU-03",
    "DU-04",
    "DU-05",
    "DU-06",
    "DU-07"
  ],
  "created_at": "2026-11-15T10:00:00Z",
  "updated_at": "2026-11-15T10:00:05Z",
  "error": null
}
```

*Example of a successfully completed Checkout execution. Non-blocking checkpoints may remain `False`.*

### 9.2 Field Definitions

| Field | Type | Description |
|---|---|---|
| `execution_id` | String (UUID) | Unique identifier for each Checkout execution. |
| `user_id` | String | User ID from the original Checkout request. |
| `status` | String | Execution status: `STARTED`, `COMPLETED`, or `FAILED`. |
| `checkpoints` | Object | WP1: 11 checkpoint flags indicating completed operations. |
| `invariants` | Object | WP2: Evaluated business invariants (`INV-01`–`INV-08`) stored as Boolean values. |
| `du_coverage` | Array[String] | WP3: Covered Definition–Use pair IDs (`DU-01`–`DU-07`). |
| `created_at` | BSON Date | Timestamp when the execution record was created. |
| `updated_at` | BSON Date | Timestamp of the most recent database update. |
| `error` | String / Null | Error message when execution fails; otherwise `null`. |

### 9.3 Persistence Behavior

- **Initialization:** `create_execution()` inserts a new document with `STARTED` status, all checkpoints set to `False`, an empty `invariants` object, and an empty `du_coverage` array.
- **Execution Updates:** `update_execution()` persists checkpoint progress during the required Checkout workflow.
- **Successful Execution:** `COMPLETED` status, invariant results, and DU coverage are persisted after all required checkpoints pass.
- **Failed Execution:** The system attempts to persist `FAILED`, the error message, and available invariant/DU coverage results.
- **Non-blocking Operations:** Successful cart clearing and email confirmation update their respective checkpoint flags without changing the completed execution status.

**Data Retrieval:** `get_execution(execution_id)` retrieves the stored execution document for monitoring and evaluation.

-----

# 10. Demo Runbook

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

**Terminal 1 — Start Frontend Port Forward**
```bash
kubectl port-forward service/frontend 8080:80
```

**Terminal 2 — Open Frontend in Browser**
```bash
open http://localhost:8080
```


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

-----------

## 11. Testing

The `tests/` directory contains unit tests, mock-based workflow tests, and integration tests for Checkout Agent v2.

### 11.1 Test Files

| Test File | Purpose | Type |
|---|---|---|
| `test_calculate_total.py` | Validate order total calculation. | Unit |
| `test_execution_state.py` | Verify execution state initialization and management. | Unit |
| `test_invariant_recorder.py` | Verify invariant recording and validation. | Unit |
| `test_invariants.py` | Validate currency and total calculation invariants. | Unit |
| `test_payment_guard.py` | Verify payment validation and guard conditions. | Unit |
| `test_ship_order.py` | Test shipping order logic using mocks. | Unit / Mock |
| `test_checkout_persistence.py` | Verify checkpoint, invariant, and execution status persistence using mocks. | Unit / Mock |
| `test_du_coverage.py` | Verify DU-pair recording and coverage across checkout scenarios. | Unit / Mock |
| `test_database.py` | Verify MongoDB execution record operations. | Integration |
| `test_database_integration.py` | Verify real MongoDB Atlas connection and CRUD operations. | Integration |
| `test_gemini.py` | Verify Gemini model connectivity and response generation. | Integration |
| `test_tool_selection.py` | Verify Gemini function selection. | Integration |
| `test_tool_execution.py` | Verify Gemini tool-call generation. | Integration |
| `test_function_response.py` | Verify Gemini function-calling round trips. | Integration |
| `test_decision_loop.py` | Test the complete LLM decision loop. | Integration |
| `test_get_product.py` | Verify ProductCatalog Service gRPC calls. | Integration |
| `test_convert_currency.py` | Verify Currency Service gRPC calls. | Integration |
| `test_shipping_quote.py` | Verify Shipping Service gRPC calls. | Integration |
| `test_checkout_integration.py` | Verify the Checkout workflow with mocked payment and shipping operations. | Integration |
| `test_grpc_checkout.py` | Verify Checkout Service through its gRPC interface. | Integration |
| `test_client.py` | Manual gRPC client for submitting Checkout requests (not a pytest test). | Manual |

### 11.2 Running Tests

Run commands from the project root with the Checkout Agent virtual environment activated.

**Run all Unit / Mock Tests:**

```bash
python -m pytest src/checkoutagent/tests/ -m "not integration" -v
```

Latest verified result: **35 passed, 17 deselected**.

**Run all Integration Tests:**

```bash
python -m pytest src/checkoutagent/tests/ -m integration -v
```

Integration tests require their corresponding external services, such as MongoDB Atlas, Gemini / Vertex AI, or backend gRPC microservices.

**Run an individual test file:**

```bash
python -m pytest src/checkoutagent/tests/test_<name>.py -v
```

Replace `test_<name>.py` with any pytest test filename from Section 11.1.

For example:

```bash
# Checkout Persistence
python -m pytest src/checkoutagent/tests/test_checkout_persistence.py -v

# DU-pair Coverage
python -m pytest src/checkoutagent/tests/test_du_coverage.py -v

# MongoDB Integration
python -m pytest src/checkoutagent/tests/test_database_integration.py -v
```

**Run the manual gRPC client:**

```bash
python src/checkoutagent/tests/test_client.py
```

This requires a running Checkout gRPC server at the address configured in the script.

**Test Markers:** Integration tests use `@pytest.mark.integration`, registered in the root `pytest.ini`, to separate external-service tests from regular regression tests.

