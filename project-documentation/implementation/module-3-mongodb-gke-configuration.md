# Module 3 — MongoDB and GKE Configuration

## Overview

This document records the configuration steps required to connect Checkout Agent v2 deployed on GKE to MongoDB Atlas. It also documents the Google Cloud Monitoring permissions required for exporting evaluation metrics.

## Technologies

- MongoDB Atlas
- Kubernetes Secrets
- Google Kubernetes Engine (GKE)
- Workload Identity Federation
- Google Cloud Monitoring
- Google Cloud CLI (`gcloud`)
- Kubernetes CLI (`kubectl`)

## Implementation Steps

### Step 3.1 — Check Existing Kubernetes Secrets

Check whether any Kubernetes Secrets exist in the `default` namespace.

```bash
kubectl get secrets -n default
```

**Result:** No existing Secrets were found in the `default` namespace.

![Check Existing Kubernetes Secrets](../figures/module-3-mongodb-gke-configuration/step-3.1-check-existing-secrets.png)

### Step 3.2 — Create MongoDB Kubernetes Secret

**1. Load MongoDB Connection URI**

Securely read the MongoDB Atlas connection string into a temporary Shell variable.

```bash
read -s MONGODB_URI; echo
```

Paste the MongoDB connection string and press Enter.

Verify that the variable is not empty without displaying its value.

```bash
if [ -n "$MONGODB_URI" ]; then
    echo "MongoDB URI loaded successfully"
else
    echo "MongoDB URI is empty"
fi
```

**Result:** MongoDB URI was successfully loaded into the local Shell variable.

![Load MongoDB URI](../figures/module-3-mongodb-gke-configuration/step-3.2.1-load-mongodb-uri.png)

**2. Create Kubernetes Secret**

Create a Kubernetes Secret containing the MongoDB connection string.

```bash
kubectl create secret generic checkoutagent-mongodb \
  --namespace=default \
  --from-literal="MONGODB_URI=$MONGODB_URI"
```

Clear the temporary Shell variable after creating the Secret.

```bash
unset MONGODB_URI
```

**Result:** The `checkoutagent-mongodb` Secret was successfully created.

![Create MongoDB Secret](../figures/module-3-mongodb-gke-configuration/step-3.2.2-create-mongodb-secret.png)

**3. Verify Kubernetes Secret**

```bash
kubectl get secret checkoutagent-mongodb -n default
```

**Result:** The Secret was verified with type `Opaque` and `DATA = 1`.

![Verify MongoDB Secret](../figures/module-3-mongodb-gke-configuration/step-3.2.3-verify-mongodb-secret.png)

### Step 3.3 — Configure Checkout Agent v2 Deployment

Update the Kubernetes Deployment manifest:

`kubernetes-manifests/checkoutagent-v2/checkoutagent-v2.yaml`

Configure the GCP Project ID and reference the MongoDB Kubernetes Secret.

```yaml
env:
  - name: GOOGLE_CLOUD_PROJECT
    value: "coen6313-onlineboutique-2026"
  - name: MONGODB_URI
    valueFrom:
      secretKeyRef:
        name: checkoutagent-mongodb
        key: MONGODB_URI
```

**Result:** The Deployment manifest was configured to inject the MongoDB URI from the Kubernetes Secret when the v2 Pod starts.

![Configure MongoDB Environment Variables](../figures/module-3-mongodb-gke-configuration/step-3.3-configure-deployment.png)

**Note:** This step updates the local Deployment manifest. Actual MongoDB connectivity from GKE will be verified after redeployment.

### Step 3.4 — Verify GKE Workload Identity

**1. Inspect Kubernetes Service Account**

```bash
kubectl get serviceaccount checkoutagent-v2 \
  -n default -o yaml
```

**Result:** The Kubernetes Service Account `checkoutagent-v2` exists in the `default` namespace.

![Verify Kubernetes Service Account](../figures/module-3-mongodb-gke-configuration/step-3.4.1-verify-service-account.png)

**2. Verify Workload Identity Pool**

```bash
gcloud container clusters list \
  --project=coen6313-onlineboutique-2026 \
  --format="table(name,location,workloadIdentityConfig.workloadPool)"
```

**Result:** The `online-boutique-cluster` has Workload Identity Federation configured.

![Verify Workload Identity Pool](../figures/module-3-mongodb-gke-configuration/step-3.4.2-verify-workload-identity.png)

### Step 3.5 — Configure Cloud Monitoring Permissions

**1. Check Existing Monitoring IAM Permissions**

```bash
gcloud projects get-iam-policy coen6313-onlineboutique-2026 \
  --flatten="bindings[].members" \
  --filter="bindings.role:roles/monitoring.metricWriter" \
  --format="table(bindings.role,bindings.members)"
```

**Result:** No explicit `roles/monitoring.metricWriter` binding was found in the project IAM policy.

![Check Monitoring IAM Permissions](../figures/module-3-mongodb-gke-configuration/step-3.5.1-check-monitoring-permissions.png)

**2. Grant Monitoring Metric Writer Role**

Grant the Monitoring Metric Writer role to the Checkout Agent v2 Workload Identity principal.

```bash
gcloud projects add-iam-policy-binding coen6313-onlineboutique-2026 \
  --role="roles/monitoring.metricWriter" \
  --member="principal://iam.googleapis.com/projects/$(gcloud projects describe coen6313-onlineboutique-2026 --format='value(projectNumber)')/locations/global/workloadIdentityPools/coen6313-onlineboutique-2026.svc.id.goog/subject/ns/default/sa/checkoutagent-v2"
```

**Result:** The IAM policy was successfully updated.

![Grant Monitoring Permissions](../figures/module-3-mongodb-gke-configuration/step-3.5.2-grant-monitoring-permissions.png)

**3. Verify Monitoring IAM Permissions**

```bash
gcloud projects get-iam-policy coen6313-onlineboutique-2026 \
  --flatten="bindings[].members" \
  --filter="bindings.role:roles/monitoring.metricWriter" \
  --format="table(bindings.role,bindings.members)"
```

**Result:** The `checkoutagent-v2` Workload Identity principal was granted `roles/monitoring.metricWriter`.

![Verify Monitoring IAM Permissions](../figures/module-3-mongodb-gke-configuration/step-3.5.3-verify-monitoring-permissions.png)

### Step 3.6 — Verify Cloud Monitoring API

Check whether the Cloud Monitoring API is enabled.

```bash
gcloud services list \
  --enabled \
  --project=coen6313-onlineboutique-2026 \
  --filter="config.name:monitoring.googleapis.com" \
  --format="table(config.name)"
```

**Result:** The `monitoring.googleapis.com` API was already enabled.

![Verify Cloud Monitoring API](../figures/module-3-mongodb-gke-configuration/step-3.6-verify-monitoring-api.png)

## Configuration Summary

| Component | Configuration Status |
|---|---|
| MongoDB Kubernetes Secret | Created and verified |
| Checkout Agent v2 Deployment Manifest | Updated |
| GKE Workload Identity | Verified |
| Monitoring Metric Writer Role | Granted and verified |
| Cloud Monitoring API | Enabled |
| GKE MongoDB Connectivity | Pending redeployment verification |
| Cloud Monitoring Metric Export | Pending runtime verification |

**Security Note:** MongoDB credentials are stored in a Kubernetes Secret rather than directly in the Deployment manifest or GitHub repository. Screenshots must not expose the MongoDB connection string.