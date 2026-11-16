# Docker Image Build and Push — Checkout Agent v2

## 1. Overview

This document provides a reusable procedure for rebuilding the Checkout Agent v2 Docker Image and publishing it to Google Artifact Registry.

The workflow is repeated whenever the Checkout Agent source code or Python dependencies are updated.

**Workflow:**

```text
Update Source Code / Dependencies
              |
              v
      Review Dockerfile
              |
              v
      Build Docker Image
              |
              v
      Verify Local Image
              |
              v
      Tag Docker Image
              |
              v
      Configure Docker Authentication
              |
              v
      Push to Artifact Registry
              |
              v
      Verify Remote Image
              |
              v
      Update GKE Deployment Image Tag
```

## 2. Configuration

| Item | Value |
|---|---|
| GCP Project | `coen6313-onlineboutique-2026` |
| Artifact Registry Location | `us-central1` |
| Repository | `checkoutagent-repo` |
| Image Name | `checkoutagent-v2` |
| Example Image Version | `v5` |
| Target Platform | `linux/amd64` |
| Dockerfile | `src/checkoutagent/Dockerfile` |
| Build Context | `src/checkoutagent/` |

**Note:** Replace `v5` with the new version number for each future rebuild.

## 3. Implementation Steps

All commands are executed from the project root directory.

### Step 3.1 — Review Dockerfile and Build Context

Verify that the Dockerfile includes the required application modules:

- Core Checkout Agent Python files
- `database.py`
- `genproto/`
- `evaluation/`
- `monitoring/`
- `requirements.txt`

Verify that `.dockerignore` excludes local environment files, credentials, virtual environments, and test files.

The MongoDB connection URI must not be embedded in the Docker Image. GKE injects `MONGODB_URI` through the existing Kubernetes Secret.

**Screenshot:**

![Step 3.1 — Dockerfile and Build Context](../figures/docker-image-build-and-push/step-3.1-dockerfile-and-build-context.png)

### Step 3.2 — Build Docker Image

```bash
docker build \
  --platform linux/amd64 \
  -t checkoutagent-v2:v5 \
  -f src/checkoutagent/Dockerfile \
  src/checkoutagent
```

**Expected Result:** Docker Build completes successfully without errors.

**Screenshot:**

![Step 3.2 — Build Docker Image](../figures/docker-image-build-and-push/step-3.2-build-docker-image.png)

### Step 3.3 — Verify Local Docker Image

```bash
docker images checkoutagent-v2
```

**Expected Result:** The new image version appears in the local Docker Image list.

**Screenshot:**

![Step 3.3 — Verify Local Docker Image](../figures/docker-image-build-and-push/step-3.3-verify-local-image.png)

### Step 3.4 — Tag Image for Artifact Registry

```bash
docker tag checkoutagent-v2:v5 \
  us-central1-docker.pkg.dev/coen6313-onlineboutique-2026/checkoutagent-repo/checkoutagent-v2:v5
```

**Expected Result:** The image is assigned the Artifact Registry repository path and version tag.

**Screenshot:**

![Step 3.4 — Tag Docker Image](../figures/docker-image-build-and-push/step-3.4-tag-docker-image.png)

### Step 3.5 — Configure Docker Authentication

```bash
gcloud auth configure-docker us-central1-docker.pkg.dev
```

**Expected Result:** Docker Credential Helper is configured or already registered correctly.

**Screenshot:**

![Step 3.5 — Configure Docker Authentication](../figures/docker-image-build-and-push/step-3.5-configure-docker-authentication.png)

### Step 3.6 — Push Image to Artifact Registry

```bash
docker push \
  us-central1-docker.pkg.dev/coen6313-onlineboutique-2026/checkoutagent-repo/checkoutagent-v2:v5
```

**Expected Result:** Docker successfully uploads the image layers and reports the image digest.

**Screenshot:**

![Step 3.6 — Push Image to Artifact Registry](../figures/docker-image-build-and-push/step-3.6-push-image.png)

### Step 3.7 — Verify Remote Image

```bash
gcloud artifacts docker images list \
  us-central1-docker.pkg.dev/coen6313-onlineboutique-2026/checkoutagent-repo \
  --include-tags
```

**Expected Result:** The new image version appears in Artifact Registry.

**Screenshot:**

![Step 3.7 — Verify Remote Image](../figures/docker-image-build-and-push/step-3.7-verify-remote-image.png)

### Step 3.8 — Update Kubernetes Deployment Image Tag

Update the `image` field in:

`kubernetes-manifests/checkoutagent-v2/checkoutagent-v2.yaml`

```yaml
image: us-central1-docker.pkg.dev/coen6313-onlineboutique-2026/checkoutagent-repo/checkoutagent-v2:v5
```

**Expected Result:** The Deployment manifest references the new Docker Image version.

**Screenshot:**

![Step 3.8 — Update Kubernetes Deployment Image Tag](../figures/docker-image-build-and-push/step-3.8-update-deployment-image.png)


### Step 3.9 — Update GKE Deployment Image

Update the Checkout Agent v2 Deployment to use the newly published Docker Image.

```bash
kubectl set image deployment/checkoutagent-v2 \
  checkoutagent-v2=us-central1-docker.pkg.dev/coen6313-onlineboutique-2026/checkoutagent-repo/checkoutagent-v2:v5
```

**Expected Result:** Kubernetes reports that the Deployment Image has been updated.

**Screenshot:**

![Step 3.9 — Update GKE Deployment Image](../figures/docker-image-build-and-push/step-3.9-update-gke-deployment-image.png)

### Step 3.10 — Verify GKE Deployment Image

Verify that the Checkout Agent v2 Deployment references the new Image version.

```bash
kubectl get deployment checkoutagent-v2 \
  -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
```

**Expected Result:** The Deployment references `checkoutagent-v2:v5`.

**Screenshot:**

![Step 3.10 — Verify GKE Deployment Image](../figures/docker-image-build-and-push/step-3.10-verify-gke-deployment-image.png)

## 4. Rebuild Notes

For each new release, update the version tag consistently in the Build, Tag, Push, Verification, and Kubernetes Deployment steps.

Do not reuse an existing release tag for different image contents.

The following operations are handled separately in the GKE Deployment and Canary Runbooks:

- Applying the Kubernetes Deployment
- Verifying Pod readiness and application functionality
- Testing MongoDB, Evaluation, and Cloud Monitoring
- Enabling Canary Traffic Splitting

**Security:** Never include `.env`, MongoDB connection credentials, or other secrets in the Docker Image or Git repository.