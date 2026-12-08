# Checkout Agent v2

## 1. Overview

This module implements the AI Agent version (v2) of the original Google Online Boutique Checkout Service.

Checkout Agent v2 uses Gemini 3.8 Flash for tool selection, Python for business execution and validation, and MongoDB for execution state persistence.

Both Checkout v1 and Checkout v2 expose the same gRPC API.

> [!IMPORTANT]
> **Checkout Agent Design**
>
> For the detailed architecture, design decisions, and implementation, see [Checkout Agent v2 Design](../../project-documentation/design/checkout-agent-design.md).

> [!IMPORTANT]
> **Experimental Execution Manual**
>
> For instructions on reproducing the experiments, see [Experimental Execution Manual](../../experiments/README.md).

> 🔴 **IMPORTANT — Access Note**
>
> The deployed GKE cluster and MongoDB Atlas database are private resources. Access can be provided to the instructor or TA upon request for project evaluation.


## 2. Project Structure

```text
src/
└── checkoutagent/
    ├── server.py          # gRPC Server Entry Point
    ├── checkout.py        # Checkout Workflow and Validation
    ├── agent.py           # Gemini Decision Loop
    ├── tools.py           # Backend gRPC Tools
    ├── state.py           # Execution State, Invariants, and DU Coverage
    ├── database.py        # MongoDB Persistence
    ├── evaluation/
    │   └── checkout_evaluator.py  # Checkout Evaluation
    ├── monitoring/
    │   └── metrics_exporter.py    # Cloud Monitoring Metrics Export
    ├── genproto/          # Generated Protobuf and gRPC Code
    ├── tests/             # Unit, Mock, and Integration Tests
    ├── figures/           # Workflow Diagrams
    ├── Dockerfile         # Docker Image Configuration
    ├── requirements.txt   # Python Dependencies
    ├── .dockerignore      # Docker Build Exclusions
    ├── .env               # Local Environment Configuration (Git-Ignored)
    └── README.md          # Execution Manual and Module Documentation
```

-----

## 3. Component Responsibilities

| File / Directory | Responsibility |
|---|---|
| `server.py` | Exposes the original Checkout gRPC API, handles incoming requests, and records request latency and status. |
| `checkout.py` | Orchestrates the Checkout workflow, validates business invariants, and records execution progress. |
| `agent.py` | Manages Gemini-based decision-making, function calling, tool dispatching, and model usage logging. |
| `tools.py` | Implements Python tools for interacting with backend microservices through gRPC. |
| `state.py` | Manages in-memory execution state, checkpoint flags, invariant results, and DU-pair coverage. |
| `database.py` | Handles MongoDB connections and execution record persistence. |
| `evaluation/checkout_evaluator.py` | Evaluates Checkout correctness, data consistency, and DU-pair coverage. |
| `monitoring/metrics_exporter.py` | Aggregates and exports evaluation metrics to Google Cloud Monitoring. |
| `genproto/` | Contains generated Python Protobuf messages and gRPC service interfaces. |
| `tests/` | Contains unit, mock-based, and integration tests. |
| `figures/` | Stores workflow diagrams. |
| `Dockerfile` | Defines the container image for Checkout Agent v2. |
| `requirements.txt` | Specifies Python package dependencies. |
| `.dockerignore` | Excludes unnecessary files from the Docker build context. |
| `.env` | Stores local environment variables, including the MongoDB connection URI. |
| `README.md` | Describes the module structure, component responsibilities, and execution manual. |

**Configuration:** Local development loads `.env` without overriding existing environment variables. The GKE deployment obtains `MONGODB_URI` from a Kubernetes Secret.

-----

## 4. Execution Manual
This manual describes how to start, configure, verify, and stop the deployed Online Boutique application with Checkout Service v1 and Checkout Agent v2.

### Step 1 — Prerequisites and Setup

**Required Tools:**

- Git
- Google Cloud CLI (`gcloud`)
- Kubernetes CLI (`kubectl`)
- GKE authentication plugin (`gke-gcloud-auth-plugin`)
- Web browser
- Bash
- Python 3

**Required Access:**

- Access to the Google Cloud project.
- Permission to manage the existing GKE cluster and Kubernetes deployments.
- Access to the MongoDB Atlas database.

**Verify the required CLI tools:**

```bash
git --version
gcloud --version
kubectl version --client
gke-gcloud-auth-plugin --version
```

**Authenticate with Google Cloud:**

```bash
gcloud auth login
gcloud config set project coen6313-onlineboutique-2026
```

**Note:** All subsequent commands should be executed from the project root directory. This manual assumes that the GKE cluster, container images, and Kubernetes deployments have already been created.



### Step 2 — Connect to the GKE Cluster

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
kubectl config set-context --current --namespace=default
```

### Step 3 — Enable Vertex AI API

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


### Step 4 — Start Online Boutique Microservices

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


### Step 5 — Configure MongoDB Atlas Connection

#### 5.1 Verify the Kubernetes Secret

```bash
kubectl get secret checkoutagent-mongodb -n default
```

If the Secret already exists and contains a valid MongoDB connection URI, reuse it.

If the Secret is missing or the connection URI needs to be updated, configure it using the following commands:

```bash
read -r -s MONGODB_URI
```

Enter the MongoDB Atlas connection URI when prompted.

```bash
kubectl create secret generic checkoutagent-mongodb \
  --from-literal=MONGODB_URI="$MONGODB_URI" \
  -n default \
  --dry-run=client -o yaml | kubectl apply -f -

unset MONGODB_URI
```

Restart Checkout Agent v2 to load the updated Secret:

```bash
kubectl rollout restart deployment/checkoutagent-v2 -n default
kubectl rollout status deployment/checkoutagent-v2 -n default
```

#### 5.2 Configure MongoDB Atlas Network Access

1. Log in to MongoDB Atlas.
2. Open the corresponding Atlas project.
3. Navigate to Network Access.
4. Verify that the GKE outbound public IP address is included in the IP Access List.
5. Add the required IP address if it is missing.

#### 5.3 Troubleshooting

If Checkout Agent v2 reports an SSL/TLS handshake error or a MongoDB connection timeout:

- Verify the MongoDB connection URI.
- Verify the database user credentials.
- Check the MongoDB Atlas IP Access List.
- Check whether the GKE outbound public IP address has changed.

The MongoDB connection will be verified during the Checkout v2 functional test.

**Security Note:** Never commit the MongoDB connection URI, database credentials, or `.env` file to GitHub.


### Step 6 — Verify Checkout Agent v2 Deployment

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
us-central1-docker.pkg.dev/coen6313-onlineboutique-2026/checkoutagent-repo/checkoutagent-v2:v6
```


### Step 7 — Open the Online Boutique Frontend

**Terminal 1 — Start Frontend Port Forward**

```bash
kubectl port-forward service/frontend 8080:80
```

**Terminal 2 — Open Frontend in Browser (macOS)**

```bash
open http://localhost:8080
```

Alternatively, open http://localhost:8080 directly in a web browser.

Keep Terminal 1 running while using the frontend.

**Expected Result:** The Online Boutique homepage is accessible.


### Step 8 — Check Current Checkout Traffic Routing

The final implementation uses Envoy to control traffic distribution between Checkout v1 and Checkout v2.

Check the current routing configuration:

```bash
bash experiments/canary/canary_controller.sh status
```

The command displays:

- Deployment status.
- Checkout Service selector.
- Current v1/v2 routing weights.
- Fault injection configuration.
- Service endpoints.

**Expected Service Selector:**

```json
{"app":"checkout-envoy"}
```

**Note:** Do not manually change the Checkout Service selector when using the Envoy-based routing architecture.


### Step 9 — Switch to Checkout v1 and Verify

Initialize the Canary environment:

```bash
bash experiments/canary/canary_controller.sh init
```

**Expected Routing Configuration:**

- Checkout v1: 100%
- Checkout v2: 0%
- Fault Injection: Disabled

Re-establish the frontend port forwarding if necessary:

```bash
kubectl port-forward service/frontend 8080:80
```

Open http://localhost:8080 in a browser.

Add a product to the shopping cart and place an order using the default demo checkout information.

**Expected Results:**

- Order confirmation page appears.
- Order ID is generated.
- Shipping Tracking ID is returned.
- The Checkout request is processed by Checkout v1.


### Step 10 — Switch to Checkout v2 and Verify

For an authorized functional test, temporarily route all Checkout traffic to v2:

```bash
bash experiments/canary/canary_controller.sh promote
```

The controller requires manual confirmation:

```text
Have all criteria passed? (yes/no):
```

Enter `yes` to confirm the temporary test switch.

**Note:** This temporary switch is for functional verification only and does not represent approval for permanent migration.

**Expected Routing Configuration:**

- Checkout v1: 0%
- Checkout v2: 100%
- Fault Injection: Disabled

Re-establish the frontend port forwarding if necessary:

```bash
kubectl port-forward service/frontend 8080:80
```

Open http://localhost:8080 in a browser.

Add a product to the shopping cart and place an order using the default demo checkout information.

**Expected Results:**

- Order confirmation page appears.
- Order ID is generated.
- Shipping Tracking ID is returned.
- Gemini successfully selects and executes the required tools.
- A new execution record is stored in MongoDB with `COMPLETED` status.
- Correctness evaluation: `True`.
- Data consistency evaluation: `True`.
- DU-pair coverage: 100%.

Only submit one test order at a time to avoid unnecessary Gemini API costs.


#### General Traffic Switching Commands

Run the following commands from the project root directory.

| Operation | Command |
|---|---|
| Initialize Canary Environment | `bash experiments/canary/canary_controller.sh init` |
| Check Current Status | `bash experiments/canary/canary_controller.sh status` |
| Switch to 100% v1 | `bash experiments/canary/canary_controller.sh rollback` |
| Switch to 100% v2 | `bash experiments/canary/canary_controller.sh promote` |
| Set 10% v2 Traffic | `bash experiments/canary/canary_controller.sh set 10` |
| Set 25% v2 Traffic | `bash experiments/canary/canary_controller.sh set 25` |
| Set 50% v2 Traffic | `bash experiments/canary/canary_controller.sh set 50` |

**Important Notes:**

- Keep the Load Generator disabled during manual traffic switching.
- Full promotion requires manual confirmation.
- Traffic switching restarts Envoy and the Frontend to apply the updated routing configuration.
- Re-establish frontend port forwarding if the connection is interrupted.
- The controller modifies the local `envoy-config.yaml` and applies the updated configuration to Kubernetes.
- Temporary functional testing does not constitute permanent migration approval.


### Step 11 — Inspect Checkout Logs

#### Checkout v1 Logs

```bash
kubectl logs deployment/checkoutservice --tail=100 --timestamps
```

#### Checkout v2 Logs

```bash
kubectl logs deployment/checkoutagent-v2 --tail=100 --timestamps
```

For live debugging:

```bash
kubectl logs -f deployment/checkoutagent-v2 --timestamps
```

The Checkout v2 logs contain:

- Gemini tool selection and execution.
- Model token usage.
- Checkout request latency and status.
- Correctness evaluation results.
- Data consistency evaluation results.
- DU-pair coverage results.
- Error messages.

#### Envoy Logs

```bash
kubectl logs deployment/checkout-envoy --tail=100 --timestamps
```

The Envoy logs can be used to verify which Checkout version processed each request and inspect its response status.


### Step 12 — Shutdown and Cleanup

#### 12.1 Restore Checkout Traffic to v1

```bash
bash experiments/canary/canary_controller.sh rollback
```

Expected: 100% v1 traffic, 0% v2 traffic, and fault injection disabled.

#### 12.2 Stop All Microservices

Stop all deployments without deleting them:

```bash
kubectl scale deployment --all --replicas=0 -n default
```

Verify:

```bash
kubectl get deployments -n default
kubectl get pods -n default
```

Expected: All application deployments show `0/0`, and no application Pods remain after termination completes.

#### 12.3 Disable Vertex AI API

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

#### 12.4 Close Local Connections

Stop any running `kubectl port-forward` or `kubectl logs -f` commands using `Ctrl+C`.

Do not delete the GKE cluster, Artifact Registry repository, or MongoDB Atlas database.


#### Important Cost Notes

- The Load Generator should remain disabled during manual testing.
- Vertex AI must be enabled before Gemini-based Checkout testing and disabled after testing.
- Scaling Kubernetes deployments to zero stops their application Pods but does not delete the Cluster.
- A retained GKE Autopilot Cluster and other Google Cloud resources may still incur charges.
- Disabling Vertex AI prevents new calls through that API but does not cancel previously incurred charges.
- Existing IAM permissions and Docker Images are preserved for future deployments.

-----------