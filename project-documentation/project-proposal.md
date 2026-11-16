# COEN6313 Project Proposal

## Agentification of Checkout Service in Google Online Boutique

**Course:** COEN6313 — Programming on Cloud  
**Project Option:** Option B — Google Online Boutique  
**Project Theme:** Theme 1 — Integration with Cloud AI Services  
**Selected Component:** Checkout Service  
**Cloud Platform:** Google Cloud Platform (GCP)  
**Development Approach:** Independent Development

---

## 1. Project Overview

This project aims to deploy Google's Online Boutique microservice application on Google Cloud Platform (GCP) and develop an AI agent version of its Checkout Service.

---

## 2. Project Objectives

This project has seven objectives, each corresponding to a task in the Technical Implementation Plan.

1. **Cloud Deployment:** Deploy and verify the original Google Online Boutique application on GCP.

2. **Checkout Agentification:** Develop an AI agent version of the Checkout Service using Gemini and Python tools while preserving the original gRPC API.

3. **MongoDB Integration and Validation:** Integrate MongoDB to persist execution status, invariant validation results, and DU-pair coverage results, while documenting the relevant data models.

4. **Docker and GKE Deployment:** Containerize and deploy Checkout Agent v2 alongside Checkout v1 on GKE.

5. **Canary Traffic Splitting:** Implement gradual traffic promotion and rollback between Checkout v1 and v2.

6. **Monitoring, Evaluation, Cost and Security:** Compare both versions using availability, p95 latency, correctness and data consistency, and cost, while managing cloud budgets and credentials.

7. **Continuous Integration:** Implement basic automated Python testing using GitHub Actions.

---

## 3. Overall System Architecture

Current System Architecture:

![Figure 1 — Overall System Architecture](figures/Figure%201%20%E2%80%94%20Overall%20System%20Architecture.png)


**Figure 1. Overall System Architecture**

Proposed Multi-Environment Deployment Architecture:

```text
            GitHub Repository
          COEN6313 Online Boutique
                    │
          ┌─────────┴─────────┐
          │                   │
          ▼                   ▼
    Environment A        Environment B
    Google Cloud         Local Environment
          │                   │
          ▼                   ▼
    GKE Autopilot       Docker / Kubernetes
          │                   │
          ▼                   ▼
    Online Boutique     Online Boutique
      v1 + v2             v1 + v2
                              │
                              ▼
                          LocalStack
                       AWS Emulated APIs

```

### 3.1 Architecture Components

| Component | Responsibility |
|---|---|
| Frontend / Client | Sends checkout requests through the existing gRPC interface |
| Kubernetes Service | Routes requests to Checkout v1 or Checkout v2 |
| Checkout Service v1 | Executes the original deterministic checkout workflow |
| Checkout Agent v2 | Uses Gemini and Python tools to orchestrate checkout operations |
| Backend Microservices | Provide Cart, Product Catalog, Currency, Shipping, Payment, and Email functionality |
| Redis | Stores existing Cart Service data |
| MongoDB | Stores Checkout Agent v2 execution state |
| Google Cloud Monitoring | Collects operational metrics |
| Cloud Billing | Tracks cloud infrastructure costs |

---

## 4. Technical Implementation Plan

### 4.1 Task 1 — Cloud Deployment

**Selected Technologies**

- Google Cloud Platform (GCP)
- Google Kubernetes Engine (GKE Autopilot)
- Kubernetes YAML Manifests

**Implementation:** Deploy the original Google Online Boutique application on GKE and verify the baseline checkout workflow.

**Subtasks:**

- [x] Create and configure the GCP project.
- [x] Configure the Cloud Billing Budget and Alerts.
- [x] Create the GKE Autopilot cluster.
- [x] Deploy the original Online Boutique microservices.
- [x] Verify Kubernetes Pods and Services.
- [x] Access the frontend through its external IP.
- [x] Complete a test order using Checkout Service v1.

### 4.2 Task 2 — Checkout Service Agentification

**Selected Technologies**

- Python
- gRPC and Protocol Buffers
- Gemini 3.8 Flash
- Google Gen AI SDK
- Python Function Calling
- Python Agent Tools

**Agent Decision-Making Strategy**

Gemini will select the next permitted action based on the current request, execution context, and previous tool results.

Python validation logic will enforce required execution constraints and prevent invalid tool arguments or unsafe operations.

**Subtasks:**

- [x] Create the Python Checkout Agent v2 service.
- [x] Generate Python gRPC code from the existing Protobuf definitions.
- [x] Implement the gRPC server using the original Checkout Service API.
- [x] Integrate Gemini Function Calling.
- [x] Implement backend tools for Cart, Product Catalog, Currency, and Shipping.
- [x] Implement the Tool Dispatcher and Multi-step Decision Loop.
- [x] Implement order total calculation and validation.
- [x] Integrate Payment and Shipping operations.
- [x] Implement basic error handling and payment safeguards.
- [x] Run local Unit Tests and gRPC Integration Tests.
- [x] Integrate Cart Clearing and Email Confirmation into the completed checkout workflow.
- [x] Reverify the complete checkout workflow after the remaining changes.


### 4.3 Task 3 — MongoDB Integration and Validation Records

**Selected Technologies:** MongoDB, PyMongo, Python.

**Implementation:** Preserve the existing 11 workflow checkpoints and use MongoDB to persist three types of execution evidence.

| Recorded Data | Description | Stored Results |
|---|---|---|
| Execution State & Checkpoints | Track execution status and 11 workflow checkpoints. | `STARTED` / `COMPLETED` / `FAILED`, Boolean checkpoint flags |
| Invariant Checking | Validate 8 business invariants. | `True` / `False` / Not Evaluated |
| DU-pair Coverage | Track 7 predefined Definition–Use pairs. | Array of covered DU IDs (`DU-01`–`DU-07`) |

**Work Package Relationships**

| Work Package | Key Question | Output |
|---|---|---|
| WP1 — Execution State Persistence | How far did the checkout execution progress? | MongoDB Execution Record |
| WP2 — Invariant Checking | Was the checkout executed correctly? | Invariant Results |
| WP3 — DU-pair Instrumentation | Were the selected data flows exercised? | Covered DU-pair IDs |

**MongoDB Configuration**

- Database: `checkout_agent`
- Collection: `executions`
- Each execution is identified by a unique `execution_id`.
- Sensitive payment information will not be stored.

**Subtasks:**

- [x] Preserve the existing 11 workflow checkpoints.
- [x] Define the MongoDB execution record schema.
- [x] Implement MongoDB connectivity and execution state persistence.
- [x] Define and implement selected workflow invariants.
- [x] Identify and instrument selected DU-pairs.
- [x] Implement storage of checkpoint, invariant, and coverage results.
- [x] Verify MongoDB record creation and updates using real Atlas integration tests.
- [x] Integrate MongoDB into the GKE deployment.


### 4.4 Task 4 — Docker, Artifact Registry and GKE Deployment

**Selected Technologies:** Docker, Google Artifact Registry, GKE Autopilot, Kubernetes.

**Implementation:** Containerize Checkout Agent v2 and deploy it alongside the original Checkout Service on GKE.

**Subtasks:**

- [x] Create the Checkout Agent v2 Dockerfile.
- [x] Build the Docker image for the GKE target architecture.
- [x] Configure Google Artifact Registry.
- [x] Push the Checkout Agent v2 image to Artifact Registry.
- [x] Configure secure Gemini access using GKE Workload Identity.
- [x] Create the Checkout Agent v2 Kubernetes Deployment and Service.
- [x] Deploy Checkout Agent v2 to GKE.
- [x] Verify that Checkout v1 and v2 can run simultaneously.
- [x] Verify connectivity to the deployed v2 gRPC Service.
- [x] Rebuild and redeploy Checkout Agent v2 after MongoDB integration.
- [x] Verify the complete checkout workflow on GKE.

### 4.5 Task 5 — Canary Traffic Splitting

**Selected Technologies:** Kubernetes Deployments, Services, Replica-based Routing.

**Implementation:** Use a shared Kubernetes Service to distribute checkout requests between v1 and v2. Adjust replica ratios to approximate the required canary stages, and record actual traffic distribution.

Replica ratios represent the target traffic distribution. Actual request distribution will be measured during testing because Kubernetes Service routing does not guarantee exact per-request percentages.

**Subtasks:**

- [x] Verify manual routing between Checkout v1 and Checkout v2 using the Kubernetes Service Selector.
- [ ] Configure shared Service routing to both versions.
- [ ] Configure compatible Pod Labels and Service Selectors.
- [ ] Implement replica-based traffic distribution.
- [ ] Configure Canary Stage 1 — 10% v2.
- [ ] Configure Canary Stage 2 — 25% v2.
- [ ] Configure Canary Stage 3 — 50% v2.
- [ ] Configure Full Promotion — 100% v2.
- [ ] Implement Rollback — 100% v1.
- [ ] Apply comparable workloads at each canary stage.
- [ ] Measure and record actual v1/v2 request distribution.
- [ ] Demonstrate at least one Promotion and one Rollback.

### 4.6 Task 6 — Monitoring, Evaluation, Cost and Security

**Selected Technologies:** Google Cloud Monitoring, Cloud Billing, Python, Gemini Usage Metrics.

**Implementation:** Collect operational and application-level metrics to compare Checkout v1 and v2 under comparable workloads. Use predefined thresholds to evaluate canary promotion and rollback decisions.

**Testing Architecture**
```text
Online Boutique Load Generator (Locust)
                 |
                 v
          Online Boutique Frontend
                 |
                 v
          Canary Traffic Routing
                 |
          +------+------+
          |             |
          v             v
     Checkout v1   Checkout v2
          |             |
          |             +------> MongoDB
          |                      WP1 / WP2 / WP3
          |                           |
          +-------------+-------------+
                        |
                        v
             Metrics & Evaluation
                        |
           +------------+------------+
           |            |            |
           v            v            v
      Availability   Latency    Correctness
           |            |       & Consistency
           +------------+------------+
                        |
                        v
              Canary Decision

Cloud Billing + Vertex AI Usage
                 |
                 v
           Cost Evaluation
```

**Evaluation Metrics and Criteria**

| Metric | Measurement | Evaluation Criteria |
|---|---|---|
| Availability | Request error rate, including non-OK gRPC responses and timeouts. | Error rate ≤ 5% |
| Latency | 95th percentile (p95) response time of v2 compared with v1. | v2 p95 ≤ 2 × v1 p95 |
| Correctness & Data Consistency | Percentage of responses satisfying expected checkout results and business invariants. | Correctness ≥ 95% |
| Cost | Cost per request, including Gemini token usage, compared with v1 and the budget. | Within the predefined cost budget |

**Canary Decision Rule:** Promote v2 when all predefined criteria are satisfied. Otherwise, roll back traffic to v1.

**Note:** The thresholds are preliminary and will be finalized after pilot testing.

**Subtasks:**

- [x] Configure the initial GCP Billing Budget and Alert Thresholds.
- [ ] Configure a Google Cloud Monitoring Dashboard.
- [ ] Collect request counts, gRPC errors, and timeouts.
- [ ] Measure p95 Response Latency for v1 and v2.
- [x] Implement response correctness and data consistency validation.
- [x] Implement MongoDB execution retrieval for correctness and data consistency evaluation.
- [x] Integrate checkout execution with the evaluation workflow.
- [x] Verify the evaluation integration using Unit / Mock Tests (53 passed).
- [x] Implement and register Checkout Agent v2 custom metric descriptors in Google Cloud Monitoring.
- [ ] Track Gemini API Calls and Token Usage.
- [ ] Record relevant GCP infrastructure costs.
- [ ] Estimate Cost per Request and Total Cost for both versions.
- [ ] Define Canary Criteria for Availability, Latency, Correctness, and Cost.
- [ ] Run the required Canary Experiments.
- [ ] Compare v1/v2 results and document Promotion/Rollback decisions.
- [ ] Record monitoring results and dashboard screenshots.
- [ ] Verify that sensitive credentials are not exposed in source code or GitHub.
- [ ] Implement version-aware request metrics instrumentation for Checkout v1 and v2.
- [ ] Generate and validate request count, gRPC error, timeout, and response latency metrics locally.

### 4.7 Task 7 — Extra Feature: GitHub Actions CI

**Selected Technologies:** GitHub Actions, Python, GitHub.

**Implementation:** Implement a basic Continuous Integration workflow that automatically executes selected Python tests when code is pushed to GitHub. Docker containerization and manual GKE deployment are covered by Task 4.

**Subtasks:**

- [x] Create `.github/workflows/checkoutagent-ci.yml`.
- [x] Configure GitHub Actions to trigger on GitHub Push and Pull Request.
- [x] Configure the Python environment and install test dependencies.
- [x] Execute automated Unit / Mock Tests without requiring live GCP services.
- [x] Verify a successful GitHub Actions CI run.
- [x] Record GitHub Actions execution evidence.

**Scope:** Automated Continuous Deployment is not included. Docker images will continue to be deployed manually to GKE.

---

## 5. Workload Design

The experiment will reuse the built-in **Locust-based Load Generator** provided by Google Online Boutique to generate realistic user traffic for Checkout v1 and Checkout Agent v2.

### 5.1 Workload Generation

| Component | Configuration |
|---|---|
| Load Generator | Google Online Boutique built-in Load Generator (Locust) |
| Workload | Simulated user sessions, including product browsing, cart operations, and Checkout |
| Target | Online Boutique Frontend |
| Traffic Routing | Canary routing between Checkout v1 and v2 |
| Load Configuration | Number of simulated users and spawn rate |
| Test Duration | Fixed duration for each Canary stage |

The same workload configuration will be applied at each stage to ensure comparable measurements.

### 5.2 Canary Workload

| Stage | Checkout v1 | Checkout v2 |
|---|---:|---:|
| Stage 1 | 90% | 10% |
| Stage 2 | 75% | 25% |
| Stage 3 | 50% | 50% |
| Stage 4 — Full Promotion | 0% | 100% |

The actual traffic distribution will be recorded and verified during each stage.

A small pilot test will be conducted to determine an appropriate workload intensity and estimate Gemini API usage costs before the full experiment.

### 5.3 Experimental Workflow

```text
Online Boutique Load Generator (Locust)
                 |
                 v
          Online Boutique Frontend
                 |
                 v
          Canary Traffic Routing
                 |
          +------+------+
          |             |
          v             v
     Checkout v1   Checkout v2
          |             |
          +------+------+
                 |
                 v
       Monitoring & Evaluation
                 |
                 v
       Availability / Latency
        Correctness / Cost
                 |
                 v
         Promotion or Rollback
```

**Evaluation:** Operational metrics will be collected through monitoring instrumentation, while Checkout v2 execution records stored in MongoDB will support correctness, data consistency, and DU-pair coverage analysis.