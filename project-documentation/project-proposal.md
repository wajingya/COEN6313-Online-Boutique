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
| Checkout Service v1 | Executes the original deterministic checkout workflow |
| Checkout Agent v2 | Uses Gemini and Python tools to orchestrate checkout operations |
| Backend Microservices | Provide Cart, Product Catalog, Currency, Shipping, Payment, and Email functionality |
| Redis | Stores existing Cart Service data |
| MongoDB | Stores Checkout Agent v2 execution state |
| ~~Kubernetes Service~~ | ~~Routes requests to Checkout v1 or Checkout v2~~ |
| Kubernetes Service | Provides a stable service endpoint for the frontend and backend services |
| Envoy Proxy | Implements weighted gRPC request routing between Checkout v1 and Checkout v2 |
| Canary Controller | Configures traffic weights, fault injection, promotion, and rollback |
| Rollback Monitor | Monitors checkout error rates and automatically triggers rollback when the threshold is violated |
| ~~Google Cloud Monitoring~~ | ~~Collects operational metrics~~ |
| Google Cloud Monitoring | Collects custom metrics and logs-based metrics and visualizes evaluation results |
| ~~Cloud Billing~~ | ~~Tracks cloud infrastructure costs~~ |
| Cloud Billing and Cost Analysis | Tracks cloud expenditure and estimates total cost and cost per request for v1 and v2 |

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

**Selected Technologies:**

- Kubernetes Deployments and Services
- ~~Replica-based Routing~~
- Envoy Proxy
- Weighted gRPC Routing
- Bash
- Python

**Original Implementation:**

~~Use a shared Kubernetes Service to distribute checkout
requests between v1 and v2. Adjust replica ratios to
approximate the required canary stages, and record actual
traffic distribution.~~

~~Replica ratios represent the target traffic distribution.
Actual request distribution will be measured during testing
because Kubernetes Service routing does not guarantee exact
per-request percentages.~~

**Updated Implementation:**

Deploy Envoy as a facade between the Online Boutique
Frontend and the two Checkout Service versions.

Envoy implements weighted gRPC request routing through
two dedicated Kubernetes Services for Checkout v1 and v2.

A Bash-based Canary Controller manages traffic weights,
fault injection, promotion, and rollback.

A Python-based Rollback Monitor observes Envoy access logs
and automatically triggers rollback when the observed
checkout error rate exceeds the predefined threshold.

**Reason for Design Change:**

Replica-based routing did not provide reliable per-request
traffic distribution because persistent gRPC connections
could remain associated with the same backend Pod.

Envoy was therefore introduced to support request-level
weighted routing without modifying the original Frontend
or Checkout Service API.

**Subtasks:**

- [x] Verify manual routing between Checkout v1 and Checkout v2.
- [x] ~~Implement replica-based traffic distribution.~~
      Implemented and tested, but replaced due to routing limitations.
- [x] Configure dedicated Kubernetes Services for v1 and v2.
- [x] Deploy Envoy as the canary routing facade.
- [x] Implement weighted gRPC request routing.
- [x] Configure Canary Stage 1 — 10% v2.
- [x] Configure Canary Stage 2 — 25% v2.
- [x] Configure Canary Stage 3 — 50% v2.
- [x] ~~Configure Full Promotion — 100% v2.~~
      Evaluate 100% v2 traffic under controlled experimental conditions.
- [x] Implement Manual Rollback — 100% v1.
- [x] Implement Envoy-based Fault Injection.
- [x] Implement Automatic Rollback Monitor.
- [x] Apply comparable workloads at each canary stage.
- [x] Measure and record actual v1/v2 request distribution.
- [x] Verify automatic rollback through fault injection.

### 4.6 Task 6 — Monitoring, Evaluation, Cost and Security

**Selected Technologies:**

- Google Cloud Monitoring
- Google Cloud Logging
- Google Cloud Billing
- Custom Metrics
- Logs-based Metrics
- PromQL
- Envoy Access Logging
- Python
- Gemini Usage Metrics
- Locust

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

| Metric | Measurement | Evaluation Criteria | Action |
|---|---|---|---|
| Availability | Checkout request error rate | ~~Error rate ≤ 5%~~ Error rate ≤ 1% | Rollback |
| Latency | p95 response latency | ~~v2 p95 ≤ 2 × v1 p95~~ v2 p95 ≤ 30 s | Rollback |
| Correctness | Percentage of evaluated executions satisfying correctness criteria | ~~Correctness ≥ 95%~~ Correctness = 100% | Rollback |
| Data Consistency | Percentage of evaluated executions satisfying data consistency criteria | Data Consistency = 100% | Rollback |
| DU-pair Coverage | Percentage of predefined DU-pairs covered | Coverage = 100% | Rollback |
| Cost | Estimated cost per request, including model usage | Cost per request ≤ $0.05 | Rollback |

**Canary Decision Rule:** Promote v2 when all predefined criteria are satisfied. Otherwise, roll back traffic to v1.

**Automatic Rollback:**

The implemented Rollback Monitor automatically triggers
rollback when the cumulative checkout error rate observed
during the monitoring session exceeds 1%.

The remaining evaluation criteria are assessed through
experimental results and manual evaluation.

**Note:** The updated thresholds were used for the final canary experiments.

**Subtasks:**

- [x] Configure Google Cloud Monitoring Dashboard.
- [x] Implement custom metrics for Correctness,
      Data Consistency, and DU-pair Coverage.
- [x] Implement logs-based metrics for Checkout v2.
- [x] Implement Envoy access logging.
- [x] Implement overall checkout request and error metrics.
- [x] Configure and verify nine monitoring charts.
- [x] Collect request counts and error rates.
- [x] Measure p95 response latency.
- [x] Track Gemini API Calls and Token Usage.
- [x] Record GCP infrastructure costs.
- [x] Implement Python-based Cost Analysis.
- [x] Estimate Total Cost and Cost per Request for v1 and v2.
- [x] Run baseline and canary experiments.
- [x] Verify automatic rollback through fault injection.
- [x] Record monitoring results and dashboard screenshots.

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
| v1 Baseline | 100% | 0% |
| v2 Baseline | 0% | 100% |
| Stage 1 | 90% | 10% |
| Stage 2 | 75% | 25% |
| Stage 3 | 50% | 50% |
| ~~Stage 4 — Full Promotion~~ Stage 4 — Controlled Evaluation | 0% | 100% |
| Automatic Rollback Experiment | 50% | 50% |
| Rollback | 100% | 0% |

**Final Workload Configuration:**

| Parameter | Value |
|---|---|
| Load Generator | Locust |
| Simulated Users | 10 |
| Spawn Rate | 1 user/s |
| Performance Experiment Duration | 5 minutes |
| Traffic Routing | Envoy Weighted Routing |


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