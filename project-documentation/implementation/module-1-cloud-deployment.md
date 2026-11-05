# Module 1 — Cloud Deployment: Implementation and Verification

## Overview
This document describes the implementation and verification process details about deploying the original Google Online Boutique application to Google Cloud Platform through using GKE Autopilot and Kubernetes. It includes creating GCP project, configuring Budget Alerts, enabling GCP APIs, creating GKE Autopilot Cluster, deploying original Online Boutique and end-to-end verification of the original checkout service. 

## Technologies
- Google Cloud Platform (GCP)
- Google Kubernetes Engine (GKE Autopilot): A fully managed Kubernetes service on Google Cloud that automatically manages cluster infrastructure and nodes.
- Kubernetes: An open-source container orchestration platform that automates the deployment, scaling, and management of containerized applications.
- Google Cloud CLI (`gcloud`)
- Kubernetes CLI (`kubectl`)

**Kubernetes is a container orchestration platform, while GKE Autopilot is a fully managed Google Cloud service that runs Kubernetes and automatically manages its underlying infrastructure.**

## Implementation Steps

### Step 2.1 — Create and Configure the GCP Project

#### Step 2.1.1 Create GCP Project

![Create the GCP Project](../figures/module-1-cloud-deployment/step-2-1-create-gcp-project.png)

#### Step 2.1.2 Verify GCP Project

![Verify the GCP Project](../figures/module-1-cloud-deployment/step-2-1-verify-gcp-project.png)

### Step 2.2 — Configure Billing Budget and Alerts

Create Billing Budget -> Define Budget Configuration -> Configure Budget Scope -> Configure Budget Amount -> Configure Alert Thresholds

![Budget Configuration](../figures/module-1-cloud-deployment/step-2-2-budget-alerts.png)


### Step 2.3 — Configure GCP Project and Check Kubernetes Engine API

**1. Configure the GCP Project**

```bash
gcloud config set project coen6313-onlineboutique
gcloud config get-value project
```

![GCP Project Configuration](../figures/module-1-cloud-deployment/step-2.3.1-configure-gcp-project.png)

**2. Check Kubernetes Engine API**

```bash
gcloud services list \
  --enabled \
  --project=coen6313-onlineboutique \
  --filter="config.name:container.googleapis.com"
```

**Result:** The Kubernetes Engine API was not enabled (`Listed 0 items`).

![Kubernetes Engine API Check](../figures/module-1-cloud-deployment/step-2.3.2-check-gke-api.png)


**3. Enable Kubernetes Engine API**

```bash
gcloud services enable container.googleapis.com \
  --project=coen6313-onlineboutique
```

**Result:** Kubernetes Engine API was enabled successfully.

![Enable Kubernetes Engine API](../figures/module-1-cloud-deployment/step-2.3.3-enable-gke-api.png)

### Step 2.4 — Create GKE Autopilot Cluster

**1. Check Existing GKE Clusters**

```bash
gcloud container clusters list \
  --project=coen6313-onlineboutique
```

**Result:** No existing GKE clusters were found in the project.

![Check Existing GKE Clusters](../figures/module-1-cloud-deployment/step-2.4.1-check-existing-clusters.png)


**2. Create GKE Autopilot Cluster**

```bash
gcloud container clusters create-auto online-boutique-cluster \
  --region=us-central1 \
  --project=coen6313-onlineboutique
```

**Result:** GKE Autopilot Cluster was created successfully with the status `RUNNING`.

![Create GKE Autopilot Cluster](../figures/module-1-cloud-deployment/step-2.4.2-create-gke-cluster.png)

**3. Verify Kubernetes Cluster Connection**

```bash
kubectl cluster-info
```

**Result:** Successfully connected to the Kubernetes Control Plane.

![Verify Kubernetes Connection](../figures/module-1-cloud-deployment/step-2.4.3-verify-cluster-connection.png)

**4. Verify Kubernetes Context**

```bash
kubectl config current-context
```

**Result:** Confirmed that the current context points to `online-boutique-cluster` in project `coen6313-onlineboutique`.

![Verify Kubernetes Context](../figures/module-1-cloud-deployment/step-2.4.4-verify-kubernetes-context.png)


### Step 2.5 — Deploy the Original Online Boutique

**1. Deploy Using the Official Release Manifest**

```bash
kubectl apply -f release/kubernetes-manifests.yaml
```

**Result:** The original Online Boutique Kubernetes resources were successfully configured using the official release manifest (v0.10.7).

![Official Online Boutique Deployment](../figures/module-1-cloud-deployment/step-2.5-release-deployment.png)


### Step 2.6 — Verify Kubernetes Pods and Services

**1. Verify Deployment Status**

```bash
kubectl get deployments
```

**Result:** The initial deployment showed that most services were not ready (`0/1`), indicating that further troubleshooting was required.

![Verify Deployment Status](../figures/module-1-cloud-deployment/step-2.6.1-verify-deployments.png)

**2. Verify Pod Status After Troubleshooting**

```bash
kubectl get pods
```

**Result:** After applying the official release manifest, all 12 Online Boutique Pods successfully reached the `1/1 Running` state.

![Verify Pod Status](../figures/module-1-cloud-deployment/step-2.6.2-verify-pods.png)


### Step 2.7 — Access the Online Boutique Frontend

**1. Retrieve the Frontend External IP**

```bash
kubectl get service frontend-external
```

**Result:** The `frontend-external` LoadBalancer Service was assigned the external IP address `35.222.43.122` on port `80`.

![Frontend External IP](../figures/module-1-cloud-deployment/step-2.7-frontend-external-ip.png)


### Step 2.7 — Access the Online Boutique Frontend

**1. Retrieve the Frontend External IP**

```bash
kubectl get service frontend-external
```

**Result:** The `frontend-external` LoadBalancer Service was assigned the external IP address `35.222.43.122` on port `80`.

![Frontend External IP](../figures/module-1-cloud-deployment/step-2.7.1-frontend-external-ip.png)

**2. Verify Frontend Accessibility**

Open the Online Boutique frontend in a browser:

http://35.222.43.122

**Result:** The Online Boutique frontend was successfully accessed, and the product catalog was displayed correctly.

![Online Boutique Frontend](../figures/module-1-cloud-deployment/step-2.7.2-frontend-access.png)


### Step 2.8 — Verify the Checkout v1 Workflow

**1. Verify Shopping Cart and Checkout Information**

Add a product to the cart and proceed to the checkout page.

**Result:** The shopping cart successfully displayed the selected product, shipping cost, total amount, and checkout information.

![Checkout Cart Verification](../figures/module-1-cloud-deployment/step-2.8.1-checkout-cart.png)

**2. Verify Order Completion**

Click `Place Order` to submit a test order.

**Result:** The original Checkout Service v1 successfully completed the order workflow. The confirmation page displayed an order confirmation number, tracking number, and total payment of $28.98.

![Checkout Order Confirmation](../figures/module-1-cloud-deployment/step-2.8.2-order-confirmation.png)
