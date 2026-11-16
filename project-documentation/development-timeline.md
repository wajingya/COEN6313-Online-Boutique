# COEN6313 — Development Timeline

## Agentification of Checkout Service in Google Online Boutique

**Project Option:** Option B — Google Online Boutique  
**Development Approach:** Independent Development  
**Project Proposal:** [Project Proposal](project-proposal.md)  
**Technical Completion Target:** November 21, 2026
**Final Presentation:** December 3, 2026

---

## 1. Development Strategy

This project follows an accelerated development schedule to recover the earlier project milestones and complete the technical implementation before the final presentation.

The implementation prioritizes the mandatory project requirements and uses the simplest feasible technologies.

The development is organized into eight tasks, with each task divided into implementation steps and acceptance criteria.

### 1.1 Schedule Overview

| Target Date | Tasks | Primary Objective |
|---|---|---|
| **November 20, 2026** | **Task 7 — Cloud Monitoring** | Complete custom metric ingestion, v1/v2 operational metrics, Cloud Monitoring Dashboard, and monitoring documentation |
| **November 20, 2026** | **Task 6 — Canary Configuration** | Configure shared Service routing, replica-based traffic stages, promotion/rollback procedures, and Canary deployment manual |
| **November 20, 2026** | **Tasks 6–7 — Pilot Testing** | Validate workload generation, actual traffic distribution, metric collection, and Gemini API usage |
| **November 21, 2026** | **Tasks 6–7 — Canary Experiments** | Execute baseline, three canary stages, full promotion, and rollback under comparable workloads |
| **November 21, 2026** | **Task 7 — Cost & Technical Verification** | Complete cost comparison, security review, technical verification, and experimental documentation |
| **November 27–28, 2026** | **Task 8 — Final Deliverables** | Prepare IEEE Report, presentation slides, backup demo, and submission package |
| **December 1–2, 2026** | **Final Review & Buffer** | Complete outstanding corrections, submission checks, and presentation rehearsal |
| **December 3, 2026** | **Task 8 — Final Presentation & Submission** | Deliver the final project presentation and complete the required submission |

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

**Selected Technologies:** Python, gRPC, Gemini 2.5 Flash, Google Gen AI SDK, Python Tools.

#### Implementation Steps

- [x] Step 3.1 — Create the Checkout Agent v2 implementation directory.
- [x] Step 3.2 — Configure the Python environment and dependencies.
- [x] Step 3.3 — Generate Python gRPC stubs from the existing Protobuf definitions.
- [x] Step 3.4 — Implement the Checkout Agent v2 gRPC server.
- [x] Step 3.5 — Integrate ~~Gemini 2.5 Flash~~(Use another Gemini Model).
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

**Selected Technologies:** Docker, Artifact Registry, GKE Autopilot, Kubernetes YAML, Secret Manager.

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
- [ ] Verify actual Cloud Monitoring time-series data ingestion.
- [ ] Configure and validate the Cloud Monitoring Dashboard.
- [x] Configure GitHub Actions for automated Python tests.
- [x] Verify successful GitHub Actions CI execution.
- [ ] Record and analyze cloud deployment costs.

---

## 4. Canary Traffic Splitting and Monitoring

### Task 6 — Canary Traffic Splitting

**Objective:** Implement configurable traffic distribution between Checkout v1 and Checkout v2.

**Selected Technologies:** Kubernetes Service, Deployments and Replica-Based Routing.

#### Implementation Steps

- [ ] Step 6.1 — Configure the shared Checkout Kubernetes Service.
- [ ] Step 6.2 — Configure v1/v2 Pod labels and Service selectors.
- [ ] Step 6.3 — Verify requests can reach both versions.
- [ ] Step 6.4 — Define the three canary stages.
- [ ] Step 6.5 — Configure replica-based traffic distribution.
- [ ] Step 6.6 — Measure actual traffic distribution.
- [ ] Step 6.7 — Define Promotion and Rollback procedures.
- [ ] Step 6.8 — Demonstrate traffic promotion.
- [ ] Step 6.9 — Demonstrate rollback to Checkout v1.
- [ ] Step 6.10 — Record routing configuration and test evidence.

#### Proposed Canary Stages

| Stage | v1 Target Ratio | v2 Target Ratio |
|---|---:|---:|
| Baseline | 100% | 0% |
| Stage 1 | 90% | 10% |
| Stage 2 | 75% | 25% |
| Stage 3 | 50% | 50% |
| Promotion | 0% | 100% |
| Rollback | 100% | 0% |

**Note:** Replica ratios provide approximate traffic distribution. Actual request distribution must be measured.

#### Acceptance Criteria

- Both versions receive traffic through the shared Service.
- Traffic distribution can be adjusted.
- At least three canary stages are configured.
- Promotion and rollback procedures work.
- Actual request distribution is recorded.

### Task 7 — Monitoring and Evaluation Setup

- [ ] Configure the Google Cloud Monitoring Dashboard.
- [ ] Configure request count and availability measurement.
- [ ] Configure p95 latency measurement.
- [x] Implement Python correctness validation scripts.
- [x] Verify relevant data consistency checks.
- [ ] Configure Gemini API usage tracking.
- [ ] Prepare the Canary Criteria Table.
- [ ] Define numerical thresholds before experimentation.
- [ ] Verify the Metrics Exporter aggregation and flush mechanism.
- [ ] Verify actual custom metric time-series ingestion.
- [ ] Implement version-aware request count, error, timeout, and latency instrumentation for Checkout v1 and v2.

---

## 5. Experiments, Cost Comparison and Technical Completion

### Task 7 — Final Monitoring and Evaluation

**Objective:** Complete the required Canary experiments and compare Checkout v1 and v2.

#### 7.1 Canary Criteria

| Metric | Preliminary Threshold |
|---|---|
| Availability | Error Rate ≤ 5% |
| Latency | v2 p95 ≤ 2 × v1 p95 |
| Correctness | ≥ 95% |
| Cost | Within predefined budget |

**Note:** These thresholds are preliminary and must be confirmed before the Canary experiments.

#### 7.2 Experimental Steps

- [ ] Establish the Checkout v1 baseline.
- [ ] Run Canary Stage 1 under a fixed workload.
- [ ] Collect and evaluate metrics.
- [ ] Run Canary Stage 2 under a comparable workload.
- [ ] Collect and evaluate metrics.
- [ ] Run Canary Stage 3 under a comparable workload.
- [ ] Collect and evaluate metrics.
- [ ] Demonstrate a successful Promotion.
- [ ] Demonstrate a Rollback after a criterion violation.
- [ ] Record actual traffic distribution.
- [ ] Save Monitoring Dashboard screenshots.


#### 7.3 Correctness and Data Consistency

- [x] Verify valid `PlaceOrderResponse` messages.
- [x] Verify order total calculations.
- [x] Verify required checkout business rules.
- [x] Verify relevant backend data consistency.
- [x] Record validation failures and successful checks.

#### 7.4 Cost Evaluation

- [ ] Record GCP infrastructure costs.
- [ ] Record Gemini API calls and token usage.
- [ ] Estimate Checkout v1 cost per request.
- [ ] Estimate Checkout v2 cost per request.
- [ ] Compare total costs.
- [ ] Document cost measurement methods and limitations.

#### 7.5 Final Technical Verification

- [ ] Verify all mandatory implementation requirements.
- [ ] Verify Docker and GitHub Actions CI.
- [ ] Verify MongoDB state management.
- [ ] Verify gRPC API compatibility.
- [ ] Verify the Monitoring Dashboard.
- [ ] Verify Canary Promotion and Rollback.
- [ ] Organize experimental results and screenshots.
- [ ] Update the GitHub repository.
- [ ] Remove unused cloud resources.

---

## 6. Examination Preparation

**Objective:** Reserve time for examination preparation.

- [ ] Prepare for the course examination if scheduled.
- [ ] Review existing project documentation if necessary.
- [ ] Address only critical project issues.

No major new implementation tasks are planned for Week 10.

---

## 7. Final Documentation and Presentation

### Task 8 — Final Deliverables

**Objective:** Complete the final report, presentation and demonstration materials.

#### Step 8.1 — Final IEEE Report

- [ ] Write the Abstract.
- [ ] Write the Introduction and Project Objectives.
- [ ] Describe the System Architecture.
- [ ] Document the Data Model and MongoDB integration.
- [ ] Explain the Checkout Agentification implementation.
- [ ] Explain the Canary migration strategy.
- [ ] Present the four evaluation metrics.
- [ ] Present v1/v2 performance and cost comparisons.
- [ ] Discuss strengths, limitations and lessons learned.
- [ ] Document individual contribution.
- [ ] Include references and project URLs.
- [ ] Verify IEEE formatting and the 5–8 page limit.

#### Step 8.2 — Final Presentation

- [ ] Prepare the 15-minute presentation.
- [ ] Present the architecture and technical implementation.
- [ ] Present Checkout v1/v2 comparison results.
- [ ] Present the Monitoring Dashboard.
- [ ] Explain Canary Promotion and Rollback.
- [ ] Discuss project limitations and lessons learned.
- [ ] Rehearse the presentation.

#### Step 8.3 — Final Demo

- [ ] Prepare the live demonstration procedure.
- [ ] Verify a Canary Traffic Step.
- [ ] Verify Rollback.
- [ ] Record a backup demonstration video.
- [ ] Prepare backup screenshots and experimental results.

#### Step 8.4 — Submission Package

- [ ] Prepare the final IEEE Report PDF.
- [ ] Prepare the final Presentation PPT/PDF.
- [ ] Prepare the complete Source Code ZIP/TAR.
- [ ] Verify the final GitHub repository.
- [ ] Verify all required submission links and filenames.

---

## 8. Final Presentation and Submission

### D4.1 — Final Presentation

**Thursday During Class**

- [ ] Deliver the 15-minute presentation.
- [ ] Demonstrate Checkout