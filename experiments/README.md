# Experimental Execution Manual

## 1. Overview

This document provides instructions for reproducing the Checkout Service v1 and Checkout Agent v2 experiments, including baseline performance testing, canary traffic splitting, and automatic rollback.

The experiments evaluate operational performance, application-level correctness, data consistency, DU-pair coverage, and execution costs.

For application startup, configuration, and functional verification, see the [Checkout Agent Execution Manual](../src/checkoutagent/README.md).


## 2. Directory Structure

```text
experiments/
├── README.md
└── canary/
    ├── canary_controller.sh
    ├── rollback_monitor.py
    ├── envoy-config.yaml
    ├── envoy-deployment.yaml
    ├── checkout-services.yaml
    ├── requirements.txt
    ├── analyze_cost.py
    ├── plot_results.py
    ├── results/
    │   ├── EXP-01-v1-baseline/
    │   ├── EXP-02-v2-baseline/
    │   ├── EXP-03-replica-routing-failed/
    │   ├── EXP-03-envoy-10-percent-canary/
    │   ├── EXP-04-envoy-25-percent-canary/
    │   ├── EXP-05-envoy-50-percent-canary/
    │   ├── EXP-06-envoy-100-percent-canary/
    │   ├── EXP-07-automatic-rollback/
    │   ├── fault-injection-smoke-test/
    │   └── model-usage-summary.txt
    └── figures/
        ├── baseline_performance.pdf / .png
        ├── canary_traffic_distribution.pdf / .png
        ├── canary_operational_performance.pdf / .png
        ├── application_level_evaluation.pdf / .png
        ├── llm_resource_consumption.pdf / .png
        ├── cost_comparison.pdf / .png
        ├── cloud_monitoring_dashboard/
        └── automatic_rollback_evidence/
```

**Note:** `EXP-03-replica-routing-failed` preserves the results of the original replica-based traffic splitting experiment. The final canary experiments use Envoy-based traffic splitting.


## 3. Experimental Setup

### 3.1 Application Environment

Before running the experiments, follow Steps 1–10 of the [Checkout Agent Execution Manual](../src/checkoutagent/README.md) to prepare and verify the application environment.

Verify that:

- All required microservices are running.
- Checkout v1 and Checkout v2 are ready.
- Vertex AI API is enabled.
- MongoDB Atlas is accessible.
- Checkout traffic is routed through Envoy.
- The Load Generator is disabled.

### 3.2 Initialize the Canary Environment

Run the following command from the project root directory:

```bash
bash experiments/canary/canary_controller.sh init
```

Expected configuration:

- Checkout v1: 100%
- Checkout v2: 0%
- Fault Injection: Disabled

### 3.3 Verify the Load Generator

```bash
kubectl get deployment loadgenerator -n default
```

Expected: `0/0` replicas before starting an experiment.


## 4. Experimental Configuration

### 4.1 Workload Configuration

The experiments use the Online Boutique Load Generator based on Locust.

| Parameter | Value |
|---|---|
| Load Generator | Locust |
| Number of Users | 10 |
| User Spawn Rate | 1 user/second |
| Experiment Duration (EXP-01–EXP-06) | 300 seconds |
| Experiment Duration (EXP-07) | Event-driven |
| User Wait Time | 1–10 seconds |
| Workload | Randomized shopping activities |

The same workload configuration is used across EXP-01 through EXP-06.

### 4.2 Workload Task Weights

| Task | Weight |
|---|---:|
| Visit Homepage | 1 |
| Change Currency | 2 |
| Browse Product | 10 |
| Add Product to Cart | 2 |
| View Cart | 3 |
| Checkout | 1 |

Product selection, currency selection, product quantity, and checkout information are randomized by the Load Generator.

### 4.3 Evaluation Criteria

| Metric | Acceptance Criterion |
|---|---|
| Checkout v2 Error Rate | ≤ 1% |
| Checkout v2 P95 Latency | ≤ 30 seconds |
| Correctness Rate | 100% |
| Data Consistency Rate | 100% |
| DU-pair Coverage | 100% |
| Estimated Cost per Checkout Request | ≤ CAD 0.05 |

Full migration requires all acceptance criteria to pass.

Automatic rollback is triggered when the monitored overall Checkout error rate exceeds 1%.


## 5. Experimental Execution

### 5.1 Common Experiment Execution Procedure

The following procedure applies to EXP-01 through EXP-06.

Run all commands from the project root directory.

#### Step 1 — Configure Checkout Traffic

Set the required v1/v2 traffic ratio according to the experiment.

Verify the routing configuration:

```bash
bash experiments/canary/canary_controller.sh status
```

Ensure that fault injection is disabled before starting the experiment.

#### Step 2 — Start the Load Generator

```bash
kubectl scale deployment loadgenerator --replicas=1 -n default
```

Wait for the Load Generator to become ready:

```bash
kubectl rollout status deployment/loadgenerator -n default
```

#### Step 3 — Run the Experiment

Allow the Load Generator to run for 300 seconds.

Monitor its execution in a separate terminal:

```bash
kubectl logs -f deployment/loadgenerator -n default
```

Do not manually submit additional Checkout requests during the experiment.

#### Step 4 — Stop the Load Generator

Save the Load Generator logs before scaling its deployment to zero.

```bash
kubectl scale deployment loadgenerator --replicas=0 -n default
```

Verify that the Load Generator has stopped:

```bash
kubectl get deployment loadgenerator -n default
```

Expected: `0/0` replicas.

#### Step 5 — Collect Experimental Results

Collect the following results for the corresponding experiment:

- Load Generator results.
- Checkout v1 and v2 logs.
- Envoy access logs.
- Cloud Monitoring metrics.
- Application-level evaluation results.

Save the collected results in a separate experiment directory.

**Note:** Stop the Load Generator before changing the traffic ratio or starting the next experiment.


### 5.2 EXP-01 — Checkout v1 Baseline

**Objective:** Establish the baseline performance of the original Checkout Service v1.

**Step 1 — Configure Traffic Routing**

```bash
bash experiments/canary/canary_controller.sh rollback
```

Expected configuration:

- Checkout v1: 100%
- Checkout v2: 0%
- Fault Injection: Disabled

**Step 2 — Run the Experiment**

Follow the common experiment execution procedure in Section 5.1.

**Step 3 — Collect Results**

Collect the following experimental results:

- Checkout request count.
- Checkout error rate.
- Average checkout latency.
- P95 checkout latency.
- Estimated execution cost.

**Result Directory:**

`experiments/canary/results/EXP-01-v1-baseline/`


### 5.3 EXP-02 — Checkout v2 Baseline

**Objective:** Establish the baseline performance of Checkout Agent v2.

**Step 1 — Configure Traffic Routing**

```bash
bash experiments/canary/canary_controller.sh promote
```

Enter `yes` when prompted to confirm the temporary experimental switch.

Expected configuration:

- Checkout v1: 0%
- Checkout v2: 100%
- Fault Injection: Disabled

**Step 2 — Run the Experiment**

Follow the common experiment execution procedure in Section 5.1.

**Step 3 — Collect Results**

Collect the following experimental results:

- Checkout request count.
- Checkout error rate.
- Average checkout latency.
- P95 checkout latency.
- Correctness rate.
- Data consistency rate.
- DU-pair coverage.
- Gemini API call count.
- Gemini token usage.
- Estimated execution cost.

**Result Directory:**

`experiments/canary/results/EXP-02-v2-baseline/`

**Note:** Routing 100% of traffic to Checkout v2 for this experiment does not represent approval for permanent migration.


### 5.4 EXP-03 — 10% Canary Traffic

**Objective:** Evaluate Checkout Agent v2 under a 10% target traffic ratio.

**Step 1 — Configure Traffic Routing**

```bash
bash experiments/canary/canary_controller.sh set 10
```

Expected configuration:

- Checkout v1: 90%
- Checkout v2: 10%
- Fault Injection: Disabled

**Step 2 — Run the Experiment**

Follow the common experiment execution procedure in Section 5.1.

**Step 3 — Collect Results**

Collect the following experimental results:

- Checkout request count for each version.
- Actual v1/v2 traffic distribution.
- Overall Checkout error rate.
- Checkout v2 error rate.
- Checkout v2 P95 latency.
- Correctness rate.
- Data consistency rate.
- DU-pair coverage.
- Gemini API call count.
- Gemini token usage.

**Result Directory:**

`experiments/canary/results/EXP-03-envoy-10-percent-canary/`

**Note:** The actual traffic distribution may differ from the configured traffic weights due to probabilistic routing and the limited number of Checkout requests.


### 5.5 EXP-04 — 25% Canary Traffic

**Objective:** Evaluate Checkout Agent v2 under a 25% target traffic ratio.

**Step 1 — Configure Traffic Routing**

```bash
bash experiments/canary/canary_controller.sh set 25
```

Expected configuration:

- Checkout v1: 75%
- Checkout v2: 25%
- Fault Injection: Disabled

**Step 2 — Run the Experiment**

Follow the common experiment execution procedure in Section 5.1.

**Step 3 — Collect Results**

Collect the following experimental results:

- Checkout request count for each version.
- Actual v1/v2 traffic distribution.
- Overall Checkout error rate.
- Checkout v2 error rate.
- Checkout v2 P95 latency.
- Correctness rate.
- Data consistency rate.
- DU-pair coverage.
- Gemini API call count.
- Gemini token usage.

**Result Directory:**

`experiments/canary/results/EXP-04-envoy-25-percent-canary/`


### 5.6 EXP-05 — 50% Canary Traffic

**Objective:** Evaluate Checkout Agent v2 under a 50% target traffic ratio.

**Step 1 — Configure Traffic Routing**

```bash
bash experiments/canary/canary_controller.sh set 50
```

Expected configuration:

- Checkout v1: 50%
- Checkout v2: 50%
- Fault Injection: Disabled

**Step 2 — Run the Experiment**

Follow the common experiment execution procedure in Section 5.1.

**Step 3 — Collect Results**

Collect the following experimental results:

- Checkout request count for each version.
- Actual v1/v2 traffic distribution.
- Overall Checkout error rate.
- Checkout v2 error rate.
- Checkout v2 P95 latency.
- Correctness rate.
- Data consistency rate.
- DU-pair coverage.
- Gemini API call count.
- Gemini token usage.

**Result Directory:**

`experiments/canary/results/EXP-05-envoy-50-percent-canary/`


### 5.7 EXP-06 — 100% Canary Traffic

**Objective:** Evaluate Checkout Agent v2 under a 100% target traffic ratio at the final stage of the canary migration experiment.

**Step 1 — Configure Traffic Routing**

```bash
bash experiments/canary/canary_controller.sh promote
```

Enter `yes` when prompted to confirm the temporary experimental switch.

Expected configuration:

- Checkout v1: 0%
- Checkout v2: 100%
- Fault Injection: Disabled

**Step 2 — Run the Experiment**

Follow the common experiment execution procedure in Section 5.1.

**Step 3 — Collect Results**

Collect the following experimental results:

- Checkout request count for each version.
- Actual v1/v2 traffic distribution.
- Overall Checkout error rate.
- Checkout v2 error rate.
- Checkout v2 P95 latency.
- Correctness rate.
- Data consistency rate.
- DU-pair coverage.
- Gemini API call count.
- Gemini token usage.

**Result Directory:**

`experiments/canary/results/EXP-06-envoy-100-percent-canary/`

**Note:** This experiment evaluates the system under 100% v2 traffic. Permanent migration requires all predefined acceptance criteria to pass.


### 5.8 EXP-07 — Automatic Rollback

**Objective:** Verify that the system automatically restores all Checkout traffic to v1 when the overall Checkout error rate exceeds 1%.

**Step 1 — Configure Canary Traffic**

```bash
bash experiments/canary/canary_controller.sh set 50
```

Expected configuration:

- Checkout v1: 50%
- Checkout v2: 50%

**Step 2 — Enable Fault Injection**

```bash
bash experiments/canary/canary_controller.sh fault enable
```

Expected configuration:

- Checkout v1: 50%
- Checkout v2: 50%
- Checkout v2 Fault Injection: 100%

Requests routed to Checkout v2 are rejected by Envoy with gRPC status 14 (UNAVAILABLE).

**Step 3 — Start the Rollback Monitor**

Install the required dependencies:

```bash
python3 -m pip install -r experiments/canary/requirements.txt
```

In a separate terminal, run:

```bash
python3 experiments/canary/rollback_monitor.py
```

Expected output:

```text
Checkout error rate monitor started.
Error rate threshold: 1%
```

The monitor reads new Envoy access logs and calculates the cumulative error rate of Checkout requests.

A request is classified as failed if its gRPC status is not 0 or its HTTP status is not 200.

**Step 4 — Generate Checkout Requests**

Keep the Load Generator disabled.

Re-establish the frontend port forwarding if necessary:

```bash
kubectl port-forward service/frontend 8080:80
```

Open http://localhost:8080 in a browser.

Manually submit Checkout requests until the monitored error rate exceeds 1% and automatic rollback is triggered.

**Step 5 — Verify Automatic Rollback**

Expected monitor output:

```text
Error rate threshold violated.
Triggering automatic rollback...
Automatic rollback completed.
```

Verify the routing configuration:

```bash
bash experiments/canary/canary_controller.sh status
```

Expected configuration:

- Checkout v1: 100%
- Checkout v2: 0%
- Fault Injection: Disabled

Re-establish the frontend port forwarding if necessary.

Submit additional Checkout requests to verify that Checkout v1 operates normally after rollback.

**Step 6 — Collect Results**

Collect the following experimental results:

- Rollback Monitor output.
- Observed Checkout error rate.
- Automatic rollback execution evidence.
- Routing configuration after rollback.
- Fault injection configuration after rollback.
- Post-rollback Checkout verification results.

**Result Directory:**

`experiments/canary/results/EXP-07-automatic-rollback/`

**Note:** This experiment is event-driven rather than time-based. The Rollback Monitor terminates after successfully executing the automatic rollback.


## 6. Results Collection and Analysis

### 6.1 Log Collection

Collect and save the logs generated during each experiment.

#### Load Generator Logs

```bash
kubectl logs deployment/loadgenerator -n default
```

#### Checkout v1 Logs

```bash
kubectl logs deployment/checkoutservice -n default
```

#### Checkout v2 Logs

```bash
kubectl logs deployment/checkoutagent-v2 -n default --timestamps
```

#### Envoy Access Logs

```bash
kubectl logs deployment/checkout-envoy -n default
```

Save the logs in a separate result directory for each experimental run.

Record the experiment start and end times to distinguish experimental requests from previous requests.

**Important:** Collect the Load Generator logs before scaling its deployment to zero. Collect the Envoy logs before changing the traffic ratio, because traffic switching restarts Envoy.

Only include log entries associated with the corresponding experimental run when calculating experimental metrics.

For cost analysis, save the timestamped Checkout v2 logs as `checkout-v2.log`.

Preserve the original experimental results when collecting data from new runs.


### 6.2 Cloud Monitoring Metrics

Open the Google Cloud Console and navigate to the Cloud Monitoring Dashboard created for this project.

Select the time range corresponding to the experiment.

Collect the following metrics:

- Checkout v2 request count.
- Checkout v2 error rate.
- Overall Checkout error rate.
- Checkout v2 P95 latency.
- Correctness rate.
- Data consistency rate.
- DU-pair coverage.
- Gemini API call count.
- Gemini token usage.

Save the relevant dashboard screenshots as experimental evidence.

**Note:** Cloud Monitoring metrics may have a reporting delay. Use the collected application logs to verify the final experimental results.


### 6.3 Cost Analysis

The `analyze_cost.py` script extracts Gemini API usage from the Checkout v2 logs and estimates model usage costs.

#### Input Files

The script reads `checkout-v2.log` from the result directories of EXP-02 through EXP-06.

The logs must include Kubernetes timestamps.

#### Run Cost Analysis

```bash
python3 experiments/canary/analyze_cost.py
```

The script reports:

- Total, successful, and failed Checkout requests.
- Gemini API call count.
- Input, output, thinking, cached, and total tokens.
- Estimated model usage costs.
- Estimated model cost per request.
- Estimated total cost and cost per request for the v1 and v2 baselines.

#### Cost Estimation Assumptions

| Parameter | Value |
|---|---:|
| Input Token Price (USD / Million) | 0.75 |
| Cached Token Price (USD / Million) | 0.075 |
| Output Token Price (USD / Million) | 3.75 |
| Thinking Token Price (USD / Million) | 3.75 |
| Daily Shared Infrastructure Cost (CAD) | 3.70 |
| Experiment Duration | 5 minutes |
| USD-to-CAD Exchange Rate | 1.40 |

**Note:** These parameters reflect the assumptions adopted in the original experiments rather than real-time pricing.

The baseline client-side request counts are manually specified in the script. Update these values when analyzing new experimental runs.


### 6.4 Result Visualization

The `plot_results.py` script generates the experimental result figures used in the final report.

#### Install Dependencies

```bash
python3 -m pip install matplotlib
```

#### Generate Figures

```bash
python3 experiments/canary/plot_results.py
```

The script generates the following figures:

| Figure | Output Filename |
|---|---|
| Baseline Performance Comparison | `baseline_performance` |
| Canary Traffic Distribution | `canary_traffic_distribution` |
| Canary Operational Performance | `canary_operational_performance` |
| Application-level Evaluation | `application_level_evaluation` |
| LLM Resource Consumption | `llm_resource_consumption` |
| Cost Comparison | `cost_comparison` |

All figures are saved in both PNG and PDF formats under:

`experiments/canary/figures/`

**Note:** The plotting script uses experimental measurements manually specified in the source code. Update these values before generating figures for new experimental runs.

Running the script overwrites existing figures with the same filenames.


## 7. Shutdown and Cleanup

After completing all experiments:

1. Save the Load Generator logs if it is still running.
2. Stop the Load Generator.
3. Stop the Rollback Monitor if it is still running.
4. Save all remaining experimental logs and results.
5. Restore all Checkout traffic to v1 and disable fault injection.
6. Shut down the application environment.

Follow Step 12 of the [Checkout Agent Execution Manual](../src/checkoutagent/README.md) to complete the shutdown procedure.

**Note:** Preserve the original experimental results, generated figures, and configuration files for future verification.