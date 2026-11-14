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
- [ ] Integrate Cart Clearing and Email Confirmation into the completed checkout workflow.
- [ ] Reverify the complete checkout workflow after the remaining changes.


### 4.3 Task 3 — MongoDB Integration and Validation Records

**Selected Technologies:** MongoDB, PyMongo, Python.

**Implementation:** Replace the existing manually defined checkpoint results with workflow invariant validation and DU-pair coverage tracking. Use MongoDB to persist execution status and validation results without storing complete raw execution logs.

**Subtasks:**

- [ ] Define a minimal set of Workflow Invariants for checkout correctness and operation ordering.
- [ ] Define selected Definition–Use (DU) Pairs for critical checkout data flows.
- [ ] Implement Invariant Checking and record Passed/Violated results.
- [ ] Implement DU-pair Coverage Tracking and record Covered/Not Covered results.
- [ ] Replace the existing checkpoint-based status tracking with the new validation results.
- [ ] Define the MongoDB `agent_states` collection schema.
- [ ] Configure MongoDB and implement Python database connectivity.
- [ ] Generate an internal Execution ID for each checkout request.
- [ ] Store Execution Status, Invariant Results, and DU Coverage Results.
- [ ] Verify MongoDB record creation, retrieval, and updates.
- [ ] Document the existing checkout-related Protobuf data structures and the new MongoDB schema.
- [ ] Integrate MongoDB connectivity into the GKE deployment.

**Note:** DU-pair coverage measures whether selected data flows are exercised; invariant checking evaluates specified correctness constraints. Sensitive payment information will not be persisted.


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
- [ ] Rebuild and redeploy Checkout Agent v2 after MongoDB integration.
- [ ] Verify the complete checkout workflow on GKE.

### 4.5 Task 5 — Canary Traffic Splitting

**Selected Technologies:** Kubernetes Deployments, Services, Replica-based Routing.

**Implementation:** Use a shared Kubernetes Service to distribute checkout requests between v1 and v2. Adjust replica ratios to approximate the required canary stages, and record actual traffic distribution.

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
             Python Test Runner
                     |
             Send PlaceOrderRequest
                     |
             +-------+-------+
             |               |
             v               v
       Checkout v1      Checkout v2
             |               |
             v               v
       gRPC Response     gRPC Response
             |               |
             +-------+-------+
                     |
                     v
              Record Results
                     |
          +----------+----------+----------+
          |          |          |          |
          v          v          v          v
     Availability  Latency  Correctness  Cost
```

**Subtasks:**

- [x] Configure the initial GCP Billing Budget and Alert Thresholds.
- [ ] Configure a Google Cloud Monitoring Dashboard.
- [ ] Collect request counts, gRPC errors, and timeouts.
- [ ] Measure p95 Response Latency for v1 and v2.
- [ ] Implement response correctness and data consistency validation.
- [ ] Track Gemini API Calls and Token Usage.
- [ ] Record relevant GCP infrastructure costs.
- [ ] Estimate Cost per Request and Total Cost for both versions.
- [ ] Define Canary Criteria for Availability, Latency, Correctness, and Cost.
- [ ] Run the required Canary Experiments.
- [ ] Compare v1/v2 results and document Promotion/Rollback decisions.
- [ ] Record monitoring results and dashboard screenshots.
- [ ] Verify that sensitive credentials are not exposed in source code or GitHub.

### 4.7 Task 7 — Extra Feature: GitHub Actions CI

**Selected Technologies:** GitHub Actions, Python, GitHub.

**Implementation:** Implement a basic Continuous Integration workflow that automatically executes selected Python tests when code is pushed to GitHub. Docker containerization and manual GKE deployment are covered by Task 4.

**Subtasks:**

- [ ] Create `.github/workflows/checkoutagent-ci.yml`.
- [ ] Configure GitHub Actions to trigger on GitHub Push and Pull Request.
- [ ] Configure the Python environment and install test dependencies.
- [ ] Execute selected automated Unit Tests without requiring live GCP services.
- [ ] Verify successful and failed CI runs.
- [ ] Record GitHub Actions execution evidence.

**Scope:** Automated Continuous Deployment is not included. Docker images will continue to be deployed manually to GKE.

---