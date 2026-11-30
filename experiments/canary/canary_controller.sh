#!/usr/bin/env bash

# Exit immediately when a command fails or an undefined
# variable is referenced.
set -euo pipefail

# Kubernetes namespace used by Online Boutique.
NAMESPACE="default"

# Kubernetes deployments for the two checkout versions.
V1_DEPLOYMENT="checkoutservice"
V2_DEPLOYMENT="checkoutagent-v2"

# Shared Kubernetes Service for checkout traffic.
CHECKOUT_SERVICE="checkoutservice"

# Load generator deployment.
LOADGENERATOR_DEPLOYMENT="loadgenerator"

# Shared label used to select both checkout versions.
SHARED_LABEL_KEY="service"
SHARED_LABEL_VALUE="checkout"

# Maximum waiting time for deployment readiness.
ROLLOUT_TIMEOUT="300s"


# Configure a shared pod label for both checkout deployments.
configure_shared_labels() {
    echo "Configuring shared pod labels..."

    # Add the shared label to the v1 pod template.
    kubectl -n "$NAMESPACE" patch deployment "$V1_DEPLOYMENT" \
        -p "{\"spec\":{\"template\":{\"metadata\":{\"labels\":{\"${SHARED_LABEL_KEY}\":\"${SHARED_LABEL_VALUE}\"}}}}}"

    # Add the shared label to the v2 pod template.
    kubectl -n "$NAMESPACE" patch deployment "$V2_DEPLOYMENT" \
        -p "{\"spec\":{\"template\":{\"metadata\":{\"labels\":{\"${SHARED_LABEL_KEY}\":\"${SHARED_LABEL_VALUE}\"}}}}}"

    echo "Shared pod labels configured successfully."
}

# Adjust deployment replicas according to the target v2 traffic ratio.
set_traffic_ratio() {
    local ratio="${1:-}"
    local v1_replicas
    local v2_replicas

    # Map the target ratio to the corresponding replica configuration.
    case "$ratio" in
        0)
            v1_replicas=1
            v2_replicas=0
            ;;
        10)
            v1_replicas=9
            v2_replicas=1
            ;;
        25)
            v1_replicas=3
            v2_replicas=1
            ;;
        50)
            v1_replicas=1
            v2_replicas=1
            ;;
        100)
            v1_replicas=0
            v2_replicas=1
            ;;
        *)
            echo "Invalid ratio. Supported values: 0, 10, 25, 50, 100."
            return 1
            ;;
    esac

    echo "Target v2 traffic ratio: ${ratio}%"
    echo "Target v1 replicas: ${v1_replicas}"
    echo "Target v2 replicas: ${v2_replicas}"

    # Ensure the target deployments are ready before reducing replicas.
    if [ "$v1_replicas" -gt 0 ]; then
        kubectl -n "$NAMESPACE" scale deployment "$V1_DEPLOYMENT" \
            --replicas="$v1_replicas"

        kubectl -n "$NAMESPACE" rollout status deployment "$V1_DEPLOYMENT" \
            --timeout="$ROLLOUT_TIMEOUT"
    fi

    if [ "$v2_replicas" -gt 0 ]; then
        kubectl -n "$NAMESPACE" scale deployment "$V2_DEPLOYMENT" \
            --replicas="$v2_replicas"

        kubectl -n "$NAMESPACE" rollout status deployment "$V2_DEPLOYMENT" \
            --timeout="$ROLLOUT_TIMEOUT"
    fi

    # Scale down the version that should receive no traffic.
    if [ "$v1_replicas" -eq 0 ]; then
        kubectl -n "$NAMESPACE" scale deployment "$V1_DEPLOYMENT" --replicas=0
    fi

    if [ "$v2_replicas" -eq 0 ]; then
        kubectl -n "$NAMESPACE" scale deployment "$V2_DEPLOYMENT" --replicas=0
    fi

    echo "Replica configuration updated."
}


# Configure the service to select both checkout versions.
configure_service_selector() {
    echo "Configuring shared service selector..."

    kubectl -n "$NAMESPACE" patch service "$CHECKOUT_SERVICE" \
        --type=json \
        -p "[{\"op\":\"replace\",\"path\":\"/spec/selector\",\"value\":{\"${SHARED_LABEL_KEY}\":\"${SHARED_LABEL_VALUE}\"}}]"

    echo "Shared service selector configured successfully."
}


# Display the current deployment and traffic routing status.
show_status() {
    echo "===== Deployment Status ====="

    kubectl -n "$NAMESPACE" get deployments \
        "$V1_DEPLOYMENT" \
        "$V2_DEPLOYMENT" \
        "$LOADGENERATOR_DEPLOYMENT"

    echo "===== Service Selector ====="

    kubectl -n "$NAMESPACE" get service "$CHECKOUT_SERVICE" \
        -o jsonpath='{.spec.selector}{"\n"}'

    echo "===== Checkout Pods ====="

    kubectl -n "$NAMESPACE" get pods \
        -l "${SHARED_LABEL_KEY}=${SHARED_LABEL_VALUE}" \
        -o wide

    echo "===== Service Endpoints ====="

    kubectl -n "$NAMESPACE" get endpointslice \
        -l "kubernetes.io/service-name=${CHECKOUT_SERVICE}" \
        -o wide
}


# Verify the Kubernetes context and load generator status.
check_safety() {
    local current_context
    local loadgenerator_replicas

    # Verify that the expected GKE cluster is selected.
    current_context=$(kubectl config current-context)

    if [ "$current_context" != "gke_coen6313-onlineboutique-2026_us-central1_online-boutique-cluster" ]; then
        echo "Error: Unexpected Kubernetes context: $current_context"
        return 1
    fi

    # Ensure that no load experiment is running.
    loadgenerator_replicas=$(kubectl -n "$NAMESPACE" \
        get deployment "$LOADGENERATOR_DEPLOYMENT" \
        -o jsonpath='{.spec.replicas}')

    if [ "$loadgenerator_replicas" != "0" ]; then
        echo "Error: Stop the load generator before changing traffic."
        return 1
    fi

    echo "Safety checks passed."
}


# Initialize the shared routing configuration.
initialize_canary() {
    check_safety

    configure_shared_labels

    # Wait for both deployment updates to complete.
    kubectl -n "$NAMESPACE" rollout status deployment "$V1_DEPLOYMENT" \
        --timeout="$ROLLOUT_TIMEOUT"

    kubectl -n "$NAMESPACE" rollout status deployment "$V2_DEPLOYMENT" \
        --timeout="$ROLLOUT_TIMEOUT"

    configure_service_selector

    show_status
}


# Process the command provided by the user.
case "${1:-}" in
    init)
        initialize_canary
        ;;
    status)
        show_status
        ;;
    set)
        check_safety
        set_traffic_ratio "${2:-}"
        show_status
        ;;
    promote)
        check_safety
        echo "Full promotion requires all evaluation criteria to pass."
        read -r -p "Have all criteria passed? (yes/no): " confirmation

        if [ "$confirmation" != "yes" ]; then
            echo "Promotion cancelled."
            exit 1
        fi

        set_traffic_ratio 100
        show_status
        ;;
    rollback)
        check_safety
        set_traffic_ratio 0
        show_status
        ;;
    *)
        echo "Usage: $0 {init|status|set <ratio>|promote|rollback}"
        echo "Supported ratios: 0, 10, 25, 50"
        exit 1
        ;;
esac