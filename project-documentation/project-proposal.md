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

The original Checkout Service (v1) will be preserved as a traditional microservice. A new Checkout Agent (v2) will be implemented using Python, gRPC, and Gemini 2.5 Flash.

The two versions will expose the same gRPC API and run simultaneously on Google Kubernetes Engine (GKE). Kubernetes-based canary routing will be used to gradually shift traffic from v1 to v2.

The project will also integrate MongoDB for agent execution state management, implement monitoring and cost tracking, and compare the two versions using predefined evaluation criteria.

The implementation will prioritize simple, maintainable technologies and reuse existing Online Boutique components wherever possible.

## 2. Project Objectives

The project has five primary technical objectives:

1. Deploy the original Google Online Boutique application on GCP.
2. Develop an AI agent version of the Checkout Service while preserving the existing gRPC API.
3. Implement configurable canary traffic splitting between Checkout v1 and Checkout v2.
4. Integrate a NoSQL database for Checkout Agent v2 execution state management.
5. Monitor and evaluate both versions using availability, latency, correctness and data consistency, and cost.

Three supporting requirements will also be addressed:

6. Document the existing data model and the additional agent state data.
7. Implement cloud cost management and secure credential handling.
8. Implement Docker containerization and basic CI using GitHub Actions.

## 3. Overall System Architecture

![Figure 1 — Overall System Architecture](figures/Figure%201%20%E2%80%94%20Overall%20System%20Architecture.png)


**Figure 1. Overall System Architecture**

The proposed system contains two versions of the Checkout Service deployed on GKE.

The original Checkout Service v1 retains its existing business logic and communicates with backend microservices through gRPC.

Checkout Agent v2 uses Gemini 2.5 Flash to select Python tools that invoke the existing backend services. MongoDB stores the agent's execution state.

Both versions are accessible through a common Kubernetes Service, which distributes requests using replica-based canary routing.

Google Cloud Monitoring and Cloud Billing provide operational monitoring and cost information.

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

## 4. Technical Implementation Plan

### 4.1 Module 1 — Cloud Deployment

**Selected Technologies**

- Google Cloud Platform (GCP)
- Google Kubernetes Engine (GKE Autopilot)
- Kubernetes YAML Manifests

**Implementation Method**

The original Google Online Boutique application will be deployed using its existing Kubernetes manifests.

The project will reuse the official microservice implementations without rewriting their internal business logic.

A dedicated GCP project will be used for independent development and deployment.

GKE Autopilot will manage the Kubernetes cluster and its underlying infrastructure.

**Implementation Steps**

1. Configure the independent GCP project.
2. Configure billing budgets and alerts before deployment.
3. Create a GKE Autopilot cluster.
4. Deploy the original Online Boutique application.
5. Verify that the required Pods and Services are running.
6. Access the frontend and verify the baseline shopping workflow.

**Acceptance Criteria**

- The GKE cluster is operational.
- Required Pods reach the Ready state.
- The frontend is accessible.
- The original Online Boutique shopping workflow operates successfully.

### 4.2 Module 2 — Checkout Service Agentification

**Selected Technologies**

- Python
- gRPC and Protocol Buffers
- Gemini 2.5 Flash
- Google Gen AI SDK
- Python Function Calling
- Python Agent Tools

**Implementation Method**

The original Checkout Service v1 will remain unchanged.

Checkout Agent v2 will be developed as a Python gRPC server implementing the same Checkout Service interface defined in the existing Protocol Buffers.

Gemini 2.5 Flash will be integrated through the Google Gen AI SDK.

The agent will use function calling to select Python tools, which communicate with existing backend microservices through gRPC.

No additional agent framework, such as LangChain, will be introduced.

**Agent Decision-Making Strategy**

The original checkout business dependencies will be preserved.

Gemini will select the next permitted action based on the current request, execution context, and previous tool results.

Python validation logic will enforce required execution constraints and prevent invalid tool arguments or unsafe operations.

Payment, shipping, and cart modification operations will remain subject to deterministic validation.

The initial implementation will prioritize successful checkout execution. Error handling will be added within the time available, without introducing unsafe automatic payment retries.

**Implementation Steps**

1. Create the Python Checkout Agent v2 service.
2. Generate Python gRPC stubs from the existing Protobuf definitions.
3. Integrate Gemini 2.5 Flash.
4. Define Python tools for backend gRPC operations.
5. Implement the tool dispatcher.
6. Implement the multi-step agent decision loop.
7. Integrate MongoDB execution state management.
8. Implement result validation and error handling.
9. Verify compatibility with the existing Checkout Service API.

**Acceptance Criteria**

- Checkout Agent v2 exposes the same gRPC API as v1.
- Gemini selects and invokes backend tools.
- The agent completes a valid checkout workflow.
- Tool arguments and execution constraints are validated.
- The final response conforms to the existing `PlaceOrderResponse` contract.

### 4.3 Module 3 — Canary Traffic Splitting

**Selected Technologies**

- Kubernetes Deployments
- Kubernetes Service
- Replica-Based Traffic Splitting
- Kubernetes YAML Configuration

**Implementation Method**

Checkout v1 and Checkout v2 will run as separate Kubernetes Deployments.

A common Kubernetes Service will route requests to Pods belonging to both versions.

The number of replicas for each version will be adjusted to approximate the desired traffic distribution.

The project will use multiple canary stages before full promotion.

**Proposed Canary Stages**

| Stage | v1 Target Ratio | v2 Target Ratio |
|---|---:|---:|
| Baseline | 100% | 0% |
| Canary Stage 1 | 90% | 10% |
| Canary Stage 2 | 75% | 25% |
| Canary Stage 3 | 50% | 50% |
| Full Promotion | 0% | 100% |
| Rollback | 100% | 0% |

These percentages represent target replica ratios rather than guaranteed request distribution.

Actual request counts will be measured during testing.

The replica counts used in each stage will be selected according to the available deployment budget.

**Promotion and Rollback**

At each canary stage, v1 and v2 will be evaluated under comparable workloads.

If the predefined monitoring criteria are satisfied, traffic may be increased toward v2.

If a criterion is violated, traffic will be routed back to v1.

**Acceptance Criteria**

- Both versions run simultaneously.
- Requests can reach both versions through the same Service.
- At least three canary stages are demonstrated before full promotion.
- At least one promotion and one rollback are demonstrated.
- Actual traffic distribution is recorded.

### 4.4 Module 4 — NoSQL Integration

**Selected Technology**

- MongoDB

**Selected Method**

MongoDB for Checkout Agent Execution State Management.

**Implementation Method**

The original Cart Service and Redis database will remain unchanged.

Checkout Agent v2 will use MongoDB to store and retrieve execution state during the checkout process.

The database will support the agent's multi-step execution rather than replace the original Cart Service database.

A single MongoDB collection, `agent_states`, will be used.

**Proposed Agent State Schema**

```json
{
  "execution_id": "generated-execution-id",
  "status": "in_progress",
  "completed_actions": ["get_cart"],
  "last_action": "get_cart",
  "intermediate_results": {}
}
```

The execution identifier will be generated internally without modifying `PlaceOrderRequest`.

The stored state will be used by the Python agent runtime to track completed actions and determine which operations are permitted next.

Only necessary execution metadata will be stored. Sensitive payment information will not be persisted.

**Implementation Steps**

1. Deploy MongoDB.
2. Create the `agent_states` collection.
3. Implement Python MongoDB connectivity.
4. Save the initial execution state.
5. Read and update execution state during tool execution.
6. Record the final execution status.
7. Verify state persistence and retrieval.

**Acceptance Criteria**

- Checkout Agent v2 successfully connects to MongoDB.
- Execution state can be created, retrieved, and updated.
- The agent runtime uses stored state during execution.
- The original Cart Service continues using Redis.

### 4.5 Module 5 — Monitoring and Evaluation

**Selected Technologies**

- Google Cloud Monitoring
- Google Cloud Monitoring Dashboard
- Python Validation Scripts
- Google Cloud Billing Reports
- Gemini API Usage Tracking

**Implementation Method**

The project will use GCP's native monitoring services wherever possible.

Python scripts will be used for application-level correctness verification and supplementary measurements.

Four mandatory evaluation criteria will be defined before canary testing.

| Metric | Measurement Method | Evaluation |
|---|---|---|
| Availability | Failed gRPC requests and timeouts divided by total requests | Compare v2 error rate against v1 |
| Latency | 95th percentile (p95) response time | Compare v2 latency against v1 |
| Correctness & Data Consistency | Python validation of responses and relevant stored data | Check business rules and API compatibility |
| Cost | Cloud Billing data and Gemini usage records | Compare cost per request and total cost |

**Canary Criteria**

A separate criteria table will be prepared before experimentation.

It will include:

- Metric
- Measurement method
- Threshold
- Action when the threshold is violated

The numerical thresholds will be finalized before the first canary experiment and documented with their rationale.

**Acceptance Criteria**

- Operational metrics are collected for both versions.
- A monitoring dashboard is available.
- Correctness tests detect invalid responses or data.
- Cost information is recorded for both versions.
- Promotion and rollback decisions are supported by predefined criteria.

### 4.6 Module 6 — Data Model Documentation

**Selected Method**

Documentation of existing Protobuf data structures and the additional MongoDB agent state schema.

**Implementation Method**

The project will reuse the existing Online Boutique data model.

The documentation will focus on the structures relevant to the Checkout Service, including checkout requests and responses, cart data, product information, and backend service results.

The additional MongoDB schema will document the execution state introduced by Checkout Agent v2.

No additional dataset will be introduced.

**Acceptance Criteria**

- Existing Checkout-related data structures are documented.
- The new MongoDB agent state schema is documented.
- The relationship between Checkout Agent v2, backend services, Redis, and MongoDB is explained.

### 4.7 Module 7 — Cost Management and Security

**Selected Technologies**

- Google Cloud Billing Budgets
- Budget Alerts
- Kubernetes and GCP Resource Labels
- Google Cloud Secret Manager
- Cloud Billing Reports
- Gemini API Usage Tracking

**Implementation Method**

A cloud budget and alert thresholds will be configured before the first deployment.

Resources will be labeled where supported to help identify the project and distinguish Checkout v1 from Checkout v2.

Cloud Billing Reports will be used to track infrastructure costs.

Gemini token usage or API call information will be recorded to estimate model-related costs.

Credentials will be stored using secure secret-management mechanisms rather than embedded in source code.

Kubernetes labels alone will not be assumed to provide accurate billing attribution; version-level cost estimates will be supported by workload measurements where necessary.

**Cost Control Strategy**

- Create GKE resources only when required.
- Remove unused clusters and cloud resources.
- Limit the number of Gemini requests during testing.
- Monitor remaining trial credits and cloud expenses.
- Avoid unnecessary infrastructure components.

**Acceptance Criteria**

- Budget alerts are configured before deployment.
- Credentials are not committed to GitHub.
- Cloud resources are appropriately identified.
- Infrastructure and model usage costs are recorded.
- Cost per request and total cost are reported for v1 and v2.

### 4.8 Module 8 — Extra Feature: Docker and CI

**Selected Technologies**

- Docker
- Google Artifact Registry
- GitHub Actions
- Manual Kubernetes Deployment

**Implementation Method**

Checkout Agent v2 will be packaged as a Docker container.

The resulting image will be stored in Google Artifact Registry and deployed manually to GKE.

GitHub Actions will provide a basic Continuous Integration workflow that runs automated tests when code is pushed.

A complete automated Continuous Deployment pipeline is not included in the initial scope.

**Implementation Steps**

1. Create the Checkout Agent v2 Dockerfile.
2. Build and test the Docker image.
3. Push the image to Artifact Registry.
4. Deploy the image to GKE.
5. Configure a GitHub Actions workflow for Python tests.
6. Verify CI execution and deployment.

**Acceptance Criteria**

- The Checkout Agent v2 Docker image builds successfully.
- The image can be deployed to GKE.
- GitHub Actions executes the configured tests.
- The CI result is visible in the GitHub repository.

---

## 5. Checkout Agent v2 Internal Workflow

![Figure 2 — Checkout Agent v2 Internal Workflow](figures/Figure%202%20%E2%80%94%20Checkout%20Agent%20v2%20Internal%20Workflow.png)

**Figure 2. Checkout Agent v2 Internal Workflow**

The Checkout Agent v2 processes a checkout request through a model-driven tool execution loop.

### 5.1 Request Processing

The client sends a `PlaceOrderRequest` through the existing gRPC interface.

The Python gRPC server extracts the request context and initializes the agent execution state.

### 5.2 Agent State Management

The agent creates an internal execution identifier and stores the initial execution state in MongoDB.

During execution, Python reads and updates the stored state to track completed actions and intermediate results.

### 5.3 Model-Driven Decision Making

Gemini 2.5 Flash receives the request context, available tool descriptions, and relevant execution information.

The model selects the next tool or proposes completion.

The Python runtime checks whether the selected operation is valid and permitted.

### 5.4 Tool Execution

Python tools invoke the existing Online Boutique backend services through gRPC.

The implementation will reuse the existing service interfaces.

The tool result is returned to the agent runtime and supplied to Gemini for the next decision.

### 5.5 Execution Loop

The agent continues selecting and executing permitted tools until the checkout process is completed or an error prevents safe continuation.

MongoDB execution state is updated during this process.

### 5.6 Final Validation and Response

The final order result is validated against the existing business rules and gRPC response contract.

The server returns a `PlaceOrderResponse` to the client.

The external API remains compatible with Checkout Service v1.

## 6. Verification and Acceptance Strategy

The project will use several levels of verification.

| Verification Level | Objective |
|---|---|
| Baseline Verification | Confirm the original Online Boutique operates correctly |
| Unit Testing | Validate Python tools, state handling, and business constraints |
| gRPC Integration Testing | Verify communication with existing backend services |
| API Compatibility Testing | Confirm v1 and v2 expose the same interface |
| NoSQL Testing | Verify MongoDB state creation, retrieval, and updates |
| Deployment Testing | Verify Checkout v1 and v2 on GKE |
| Canary Testing | Verify routing, promotion, and rollback |
| Monitoring Evaluation | Compare the four required metrics |

The project will distinguish between functionality that is designed, implemented, tested, and deployed.

A feature will only be reported as completed after its acceptance criteria have been verified.

## 7. Technical Constraints and Risks

### 7.1 Cloud Cost

GKE and other cloud services may consume trial credits while running.

**Mitigation:** Configure budgets before deployment, limit cloud resource runtime, and remove unused resources.

### 7.2 LLM Reliability

Gemini may select incorrect tools or generate invalid arguments.

**Mitigation:** Validate tool arguments and enforce deterministic execution constraints in Python.

### 7.3 Payment and Side Effects

Repeated payment or shipping operations may cause inconsistent business outcomes.

**Mitigation:** Enforce required operation ordering and avoid unsafe automatic retries. Ambiguous payment outcomes will not be treated as successful without verification.

### 7.4 Canary Routing Accuracy

Replica-based routing does not guarantee exact traffic percentages.

**Mitigation:** Record actual request distribution and evaluate observed results rather than assuming the target replica ratio was achieved.

### 7.5 Monitoring Cost and Coverage

Some application-level metrics may not be available automatically through Cloud Monitoring.

**Mitigation:** Use existing cloud metrics where possible and add limited application instrumentation or Python-based measurement when necessary.

### 7.6 Development Schedule

The project must be completed within a limited development period.

**Mitigation:** Prioritize mandatory requirements, reuse existing Online Boutique components, avoid unnecessary frameworks, and validate each module incrementally.

## 8. Expected Deliverables

The final project will provide:

1. An independent GitHub repository containing the project source code.
2. The original Checkout Service v1 and the new Checkout Agent v2.
3. Docker and Kubernetes deployment configurations.
4. MongoDB agent execution state integration.
5. Canary routing configurations and experiment results.
6. A monitoring dashboard and evaluation results.
7. Cloud cost monitoring and comparison.
8. A final presentation and live demonstration, including canary promotion and rollback.
9. A final IEEE-format project report and complete source code package.