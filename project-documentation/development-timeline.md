# COEN6313 — Development Timeline

## Agentification of Checkout Service in Google Online Boutique

**Project Option:** Option B — Google Online Boutique  
**Development Approach:** Independent Development  
**Project Proposal:** [Project Proposal](project-proposal.md)  
**Technical Completion Target:** ~~November 21, 2026~~
**Actual Technical Completion:** November 30, 2026
**Final Presentation:** December 3, 2026  
**Final Documentation and Repository Cleanup:** December 8, 2026 (in progress)

---

## 1. Development Strategy

This project follows an accelerated development schedule to recover the earlier project milestones and complete the technical implementation before the final presentation.

The implementation prioritizes the mandatory project requirements and uses the simplest feasible technologies.

The development is organized into eight tasks, with each task divided into implementation steps and acceptance criteria.

### 1.1 Schedule Overview

| Date / Period | Tasks | Primary Objective |
|---|---|---|
| September–October 2026 | Tasks 1–2 | Project planning, independent repository setup, and baseline cloud deployment |
| October–November 2026 | Task 3 | Checkout Agent v2 implementation and local verification |
| November 14–16, 2026 | Task 4 | MongoDB integration, execution persistence, invariant checking, and DU-pair instrumentation |
| Mid–Late November 2026 | Task 5 | Docker containerization, Artifact Registry, and GKE deployment verification |
| November 29–30, 2026 | Task 6 | Envoy-based canary routing, fault injection, and automatic rollback |
| November 29–30, 2026 | Task 7 | Monitoring dashboard, baseline and canary experiments, cost comparison, and technical verification |
| November 30–December 2, 2026 (planned) | Task 8 | Final report, presentation slides, demo preparation, and submission package |
| November 30–December 7, 2026 | Task 8 | Final report, presentation slides, demo preparation, and submission package |
| December 3, 2026 | Task 8 | Final presentation and live demonstration |
| December 7, 2026 | Task 8 | Final report and slides submission |
| December 8, 2026 | Task 8 | Final documentation and repository cleanup |

---

## 2. Milestone

### Task 1 — Project Foundation & Planning

**Objective:** Establish the independent project and finalize the technical design.

#### Implementation Steps

- [x] Step 1.1 — Select Option B: Google Online Boutique.
- [x] Step 1.2 — Select Checkout Service for Agentification.
- [x] Step 1.3 — Clone the original Online Boutique repository.
- [x] Step 1.4 — Create the independent GitHub repository.
- [x] Step 1.5 — Configure Git remotes and push the baseline.
- [x] Step 1.6 — Select technologies for all eight implementation modules.
- [x] Step 1.7 — Design the Overall System Architecture.
- [x] Step 1.8 — Design the Checkout Agent v2 Internal Workflow.
- [x] Step 1.9 — Prepare the Project Proposal.
- [x] Step 1.10 — Review the technical scope and implementation plan.
- [x] Step 1.11 — Finalize the Development Timeline.

#### Acceptance Criteria

- The independent GitHub repository contains the original Online Boutique source code.
- The Project Proposal describes all eight technical modules.
- Both architecture diagrams are included and correctly rendered.
- The Development Timeline identifies implementation tasks, milestones and acceptance criteria.

**Deliverable:** Project Proposal, Architecture Diagrams and Development Timeline.

### Task 2 — Original Online Boutique Baseline

**Objective:** Deploy and verify the original Online Boutique application on GCP.

**Selected Technologies:** GCP, GKE Autopilot, Kubernetes YAML.

#### Implementation Steps

- [x] Step 2.1 — Create and configure the independent GCP project.
- [x] Step 2.2 — Configure Billing Budget and Alert Thresholds.
- [x] Step 2.3 — Enable the required GCP APIs.
- [x] Step 2.4 — Create the GKE Autopilot cluster.
- [x] Step 2.5 — Deploy the original Online Boutique using the official Kubernetes manifests.
- [x] Step 2.6 — Verify Kubernetes Pods and Services.
- [x] Step 2.7 — Access the Online Boutique frontend.
- [x] Step 2.8 — Test the original Checkout v1 workflow.
- [x] Step 2.9 — Record deployment and verification evidence.

#### Acceptance Criteria

- The GKE cluster is operational.
- Required Pods are Ready.
- The frontend is accessible.
- Checkout v1 successfully completes a test order.
- Deployment and testing evidence is recorded.

**Deliverable:** Deployed and verified Online Boutique baseline.

### Task 3 — Checkout Agent v2 Implementation

**Objective:** Implement a functional AI agent version of the Checkout Service while preserving the existing gRPC API.

**Selected Technologies:** Python, gRPC,
~~Gemini 2.5 Flash~~ Gemini 3.8 Flash,
Google Gen AI SDK, Python Tools.

#### Implementation Steps

- [x] Step 3.1 — Create the Checkout Agent v2 implementation directory.
- [x] Step 3.2 — Configure the Python environment and dependencies.
- [x] Step 3.3 — Generate Python gRPC stubs from the existing Protobuf definitions.
- [x] Step 3.4 — Implement the Checkout Agent v2 gRPC server.
- [x] Step 3.5 — Integrate ~~Gemini 2.5 Flash~~ Gemini 3.8 Flash through Vertex AI.
- [x] Step 3.6 — Reuse and verify the existing `get_cart()` tool.
- [x] Step 3.7 — Implement the remaining required backend gRPC tools.
- [x] Step 3.8 — Implement Function Declarations and the Tool Dispatcher.
- [x] Step 3.9 — Implement the Multi-step Agent Decision Loop.
- [x] Step 3.10 — Implement the complete Checkout business workflow.
- [x] Step 3.11 — Implement deterministic tool validation and execution constraints.
- [x] Step 3.12 — Implement basic error handling.
- [x] Step 3.13 — Validate `PlaceOrderResponse` compatibility.
- [x] Step 3.14 — Execute local integration tests.
- [x] Step 3.15 — Record test outputs and verification evidence.

#### Acceptance Criteria

- The Python gRPC server implements the original Checkout Service interface.
- Gemini selects and invokes backend tools.
- The Agent completes a valid checkout workflow.
- Required business constraints are enforced.
- The final response conforms to the original `PlaceOrderResponse` definition.
- Local integration tests pass.

**Deliverable:** Functional Checkout Agent v2 with verified local execution.

### Task 4 — MongoDB Agent State Integration

**Objective:** Integrate MongoDB into Checkout Agent v2 for execution state management.

**Selected Technology:** MongoDB.

**Implementation Note:** Task 4 is developed together with Task 3 because MongoDB state management is part of the Checkout Agent v2 runtime.

#### Implementation Steps

- [x] Step 4.1 — Configure MongoDB Atlas and establish database connectivity.
- [x] Step 4.2 — Define the `checkout_agent.executions` collection schema.
- [x] Step 4.3 — Implement Python MongoDB connectivity using PyMongo.
- [x] Step 4.4 — Generate a unique `execution_id` for each checkout execution.
- [x] Step 4.5 — Persist the initial execution status.
- [x] Step 4.6 — Implement execution record retrieval.
- [x] Step 4.7 — Persist 11 workflow checkpoints and intermediate execution results.
- [x] Step 4.8 — Record final execution status (`COMPLETED` / `FAILED`).
- [x] Step 4.9 — Integrate 8 business invariants and 7 DU-pair instrumentation points.
- [x] Step 4.10 — Verify MongoDB persistence and retrieval using local and GKE integration tests.

#### Acceptance Criteria

- Checkout Agent v2 successfully connects to MongoDB.
- Execution state can be created, read and updated.
- The Agent runtime persists execution state and validation evidence to MongoDB.
- The original Cart Service and Redis remain unchanged.
- Sensitive payment credentials are not stored in MongoDB.

**Deliverable:** Checkout Agent v2 with functional MongoDB state management.

---

## 3. Docker, Artifact Registry and GKE Deployment

### Task 5 — Docker, Artifact Registry and GKE Deployment

**Objective:** Deploy the completed Checkout Agent v2 alongside Checkout v1 on GKE.

**Selected Technologies:** Docker, Artifact Registry, GKE Autopilot, Kubernetes YAML, ~~Secret Manager~~ Kubernetes Secrets, Workload Identity Federation.

#### Implementation Steps

- [x] Step 5.1 — Create the Checkout Agent v2 Dockerfile.
- [x] Step 5.2 — Build the Docker image for the GKE target architecture.
- [x] Step 5.3 — Configure Google Artifact Registry.
- [x] Step 5.4 — Push Docker Image v5 to Artifact Registry.
- [x] Step 5.5 — Configure secure Gemini access using GKE Workload Identity.
- [x] Step 5.6 — Create the Checkout Agent v2 Kubernetes Deployment and Service.
- [x] Step 5.7 — Configure and verify MongoDB Atlas connectivity from GKE.
- [x] Step 5.8 — Verify backend gRPC Service connectivity.
- [x] Step 5.9 — Deploy Checkout Agent v2 Docker Image v5 to GKE.
- [x] Step 5.10 — Verify Checkout v1 and v2 deployment compatibility.
- [x] Step 5.11 — Verify Checkout Agent v2 through Frontend Checkout and manual gRPC integration testing.
- [x] Step 5.12 — Record GKE deployment, MongoDB persistence, and evaluation evidence.
- [x] Step 5.13 — Rebuild Checkout Agent v2 as Docker Image v6 with the final monitoring instrumentation.
- [x] Step 5.14 — Push Docker Image v6 to Artifact Registry.
- [x] Step 5.15 — Deploy Docker Image v6 to GKE and verify its functionality.
- [x] Step 5.16 — Freeze Docker Image v6 for the formal performance experiments.

#### Acceptance Criteria

- The Checkout Agent v2 Docker image builds successfully.
- The image is stored in Artifact Registry.
- Checkout v1 and v2 run simultaneously on GKE.
- Checkout Agent v2 communicates with Gemini, MongoDB and backend services.
- A test request completes successfully through the deployed v2 service.

### Task 7 — Initial Monitoring and CI Setup

- [x] Enable the Google Cloud Monitoring API.
- [x] Configure Monitoring Metric Writer permissions.
- [x] Implement the initial Checkout Agent v2 Metrics Exporter.
- [x] Register three custom metric descriptors for Correctness, Data Consistency, and DU-pair Coverage.
- [x] Verify actual Cloud Monitoring time-series data ingestion.
- [x] Configure and validate the Cloud Monitoring Dashboard.
- [x] Configure GitHub Actions for automated Python tests.
- [x] Verify successful GitHub Actions CI execution.
- [x] Record and analyze cloud deployment costs.

---

## 4. Canary Traffic Splitting and Monitoring

### Task 6 — Canary Traffic Splitting

**Objective:** Implement configurable traffic distribution
and rollback between Checkout v1 and Checkout v2.

**Selected Technologies:** Kubernetes Services,
Deployments, ~~Replica-Based Routing~~, Envoy Proxy,
Weighted gRPC Routing, Bash, and Python.

**Design Revision:**

~~Use Kubernetes replica ratios to distribute checkout
traffic between v1 and v2.~~

Replica-based routing was implemented and tested but
did not provide reliable per-request traffic distribution
because of persistent gRPC connections.

Envoy was introduced as the routing facade to implement
weighted request routing without modifying the original
Frontend or Checkout Service API.

#### Implementation Steps

- [x] Step 6.1 — Configure the shared Checkout Kubernetes Service.
- [x] Step 6.2 — Configure v1/v2 Pod labels and Service selectors.
- [x] Step 6.3 — Verify requests can reach both versions.
- [x] Step 6.4 — Define the three canary stages.
- [x] Step 6.5 — ~~Configure replica-based traffic distribution.~~ Implement Envoy-based weighted gRPC routing.
- [x] Step 6.6 — Measure actual traffic distribution.
- [x] Step 6.7 — Implement the Bash-based Canary Controller.
- [x] Step 6.8 — Verify incremental traffic promotion and controlled 100% v2 evaluation.
- [x] Step 6.9 — Implement and verify manual rollback.
- [x] Step 6.10 — Implement Envoy-based fault injection.
- [x] Step 6.11 — Implement the Python-based Automatic Rollback Monitor.
- [x] Step 6.12 — Verify automatic rollback through fault injection.
- [x] Step 6.13 — Record routing configurations and experimental evidence.

#### Canary Stages

| Stage | v1 Target Ratio | v2 Target Ratio |
|---|---:|---:|
| v1 Baseline | 100% | 0% |
| v2 Baseline | 0% | 100% |
| Stage 1 | 90% | 10% |
| Stage 2 | 75% | 25% |
| Stage 3 | 50% | 50% |
| ~~Full Promotion~~ Controlled Evaluation | 0% | 100% |
| Automatic Rollback Experiment | 50% | 50% |
| Rollback | 100% | 0% |

**Note:** Envoy routing weights represent target traffic
ratios. Actual request distribution is measured during
each experiment.

Full promotion was not approved because Checkout v2
violated the predefined availability criterion.

#### Acceptance Criteria

- [x] Both versions receive traffic through the Envoy facade.
- [x] Traffic weights can be adjusted.
- [x] At least three canary stages are configured and tested.
- [x] Actual request distribution is recorded.
- [x] Manual rollback is verified.
- [x] Automatic rollback is verified through fault injection.

**Deliverable:** Envoy-based Canary Routing, Canary
Controller, Fault Injection, and Automatic Rollback Monitor.

**Completion Date:** November 30, 2026.

### Task 7 — Monitoring and Evaluation Setup

- [x] Configure the Google Cloud Monitoring Dashboard.
- [x] Configure request count and availability measurement.
- [x] Configure p95 latency measurement.
- [x] Implement Python correctness validation.
- [x] Verify relevant data consistency checks.
- [x] Configure Gemini API calls and token usage tracking.
- [x] Prepare the Canary Criteria Table.
- [x] Define numerical thresholds before formal experimentation.
- [x] Verify custom metric time-series ingestion.
- [x] Implement Checkout v2 structured request logging.
- [x] Implement Checkout v2 logs-based metrics.
- [x] Implement Envoy access logging.
- [x] Implement overall checkout request and error metrics.
- [x] Configure and verify nine monitoring charts.
- [x] Verify the Overall Checkout Error Rate chart through fault injection.

---

## 5. Experiments, Cost Comparison and Technical Completion

### Task 7 — Final Monitoring and Evaluation

**Objective:** Complete the required Canary experiments and compare Checkout v1 and v2.

#### 7.1 Canary Criteria

| Metric | Measurement | Final Threshold | Action |
|---|---|---|---|
| Availability | Checkout error rate | ~~≤ 5%~~ ≤ 1% | Rollback |
| Latency | p95 response latency | ~~≤ 2 × v1 p95~~ ≤ 30 s | Rollback |
| Correctness | Passed correctness evaluations | ~~≥ 95%~~ 100% | Rollback |
| Data Consistency | Passed consistency evaluations | 100% | Rollback |
| DU-pair Coverage | Covered predefined DU-pairs | 100% | Rollback |
| Cost | Estimated cost per request | ≤ $0.05 | Rollback |

**Note:** Automatic rollback is implemented for the
cumulative checkout error rate observed during a monitoring
session. Other criteria are evaluated manually using
experimental results.


#### 7.2 Experimental Steps

- [x] EXP-01 — Checkout v1 Baseline.
- [x] EXP-02 — Checkout v2 Baseline.
- [x] EXP-03 — Envoy 10% Canary.
- [x] EXP-04 — Envoy 25% Canary.
- [x] EXP-05 — Envoy 50% Canary.
- [x] EXP-06 — Controlled 100% v2 Evaluation.
- [x] EXP-07 — Fault Injection and Automatic Rollback.
- [x] Record actual traffic distribution.
- [x] Collect availability and latency results.
- [x] Collect correctness, data consistency, and DU-pair coverage results.
- [x] Record Gemini API calls and token usage.
- [x] Verify manual and automatic rollback.
- [x] Save experimental logs and monitoring screenshots.
- [x] Complete the final Dashboard Smoke Test.

**Workload Configuration:** 10 simulated users,
1 user/s spawn rate, and 5 minutes per formal
performance experiment.

**Experimental Note:** Each formal performance configuration
was evaluated once. The automatic rollback experiment was
event-driven rather than a fixed-duration performance test.


#### 7.3 Correctness and Data Consistency

- [x] Verify valid `PlaceOrderResponse` messages.
- [x] Verify order total calculations.
- [x] Verify required checkout business rules.
- [x] Verify relevant backend data consistency.
- [x] Record validation failures and successful checks.

#### 7.4 Cost Evaluation

- [x] Record GCP infrastructure costs.
- [x] Record Gemini API calls and token usage.
- [x] Implement the Python Cost Analysis script.
- [x] Estimate Checkout v1 cost per request.
- [x] Estimate Checkout v2 cost per request.
- [x] Compare estimated total costs.
- [x] Save cost analysis results.

| Cost Metric (CAD) | Checkout v1 | Checkout v2 |
|---|---:|---:|
| Estimated Total Cost | 0.012847 | 0.296575 |
| Estimated Cost per Request | 0.000494 | 0.019772 |

**Note:** Costs are estimated using shared infrastructure
cost allocation, model token usage, assumed model pricing,
and an assumed exchange rate. They do not represent exact
per-request billing records.

#### 7.5 Final Technical Verification

- [x] Verify Docker and GitHub Actions CI.
- [x] Verify MongoDB state management.
- [x] Verify gRPC API compatibility.
- [x] Verify the Monitoring Dashboard.
- [x] Verify Canary Traffic Splitting.
- [x] Verify Manual and Automatic Rollback.
- [x] Save experimental results and screenshots.
- [x] Update the GitHub repository.
- [x] Scale GKE application deployments to zero.
- [x] Verify that no application Pods remain running.
- [x] Confirm MongoDB Atlas Free Tier configuration.
- [x] Confirm Vertex AI API is disabled.
- [x] Complete final mandatory requirement and submission review.

**Technical Completion Date:** November 30, 2026.

---

## 6. Final Documentation and Presentation

### Task 8 — Final Deliverables

**Objective:** Complete the final report, presentation and demonstration materials.

#### Step 8.1 — Final IEEE Report

- [x] Write the Abstract.
- [x] Write the Introduction and Project Objectives.
- [x] Describe the System Architecture.
- [x] Document the Data Model and MongoDB integration.
- [x] Explain the Checkout Agentification implementation.
- [x] Explain the Canary migration strategy.
- [x] Present the four evaluation metrics.
- [x] Present v1/v2 performance and cost comparisons.
- [x] Discuss strengths, limitations and lessons learned.
- [x] Document individual contribution.
- [x] Include references and project URLs.
- [x] Verify IEEE formatting and the 5–8 page limit.

#### Step 8.2 — Final Presentation

- [x] Prepare the 15-minute presentation.
- [x] Present the architecture and technical implementation.
- [x] Present Checkout v1/v2 comparison results.
- [x] Present the Monitoring Dashboard.
- [x] Explain Canary Promotion and Rollback.
- [x] Discuss project limitations and lessons learned.
- [x] Rehearse the presentation.

#### Step 8.3 — Final Demo

- [x] Prepare the live demonstration procedure.
- [x] Verify a Canary Traffic Step.
- [x] Verify Rollback.
- [x] Record a backup demonstration video.
- [x] Prepare backup screenshots and experimental results.

#### Step 8.4 — Submission Package

- [x] Prepare the final IEEE Report PDF.
- [x] Prepare the final Presentation PPT/PDF.
- [x] Prepare the complete Source Code ZIP/TAR.
- [x] Verify the final GitHub repository.
- [x] Verify all required submission links and filenames.

**Start Date:** November 30, 2026.

**Original Target Completion Date:** December 2, 2026.

**Actual Presentation Date:** December 3, 2026.

**Final Report and Slides Submission Date:** December 7, 2026.

**Final Documentation and Repository Cleanup Date:** December 8, 2026.

---

## 7. Final Presentation and Submission

### D4.1 — Final Presentation

**Thursday During Class**

- [x] Deliver the 15-minute presentation.
- [x] Demonstrate Checkout