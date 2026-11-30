#!/usr/bin/env bash

# Exit when a command fails or an undefined variable is referenced.
set -euo pipefail

# Kubernetes namespace and expected GKE context.
NAMESPACE="default"
EXPECTED_CONTEXT="gke_coen6313-onlineboutique-2026_us-central1_online-boutique-cluster"

# Kubernetes deployments.
V1_DEPLOYMENT="checkoutservice"
V2_DEPLOYMENT="checkoutagent-v2"
ENVOY_DEPLOYMENT="checkout-envoy"
FRONTEND_DEPLOYMENT="frontend"
LOADGENERATOR_DEPLOYMENT="loadgenerator"

# Original Kubernetes Service for checkout traffic.
CHECKOUT_SERVICE="checkoutservice"

# Envoy routing configuration.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENVOY_CONFIG="${SCRIPT_DIR}/envoy-config.yaml"
ENVOY_CONFIGMAP="checkout-envoy-config"

# Maximum waiting time for deployment readiness.
ROLLOUT_TIMEOUT="300s"


# Update Envoy routing weights according to the target v2 traffic ratio.
set_traffic_ratio() {
    local ratio="${1:-}"
    local v1_weight
    local v2_weight

    # Validate the supported canary traffic ratios.
    case "$ratio" in
        0|10|25|50|100)
            ;;
        *)
            echo "Error: Unsupported traffic ratio: $ratio"
            return 1
            ;;
    esac

    # Calculate the routing weights for both checkout versions.
    v2_weight="$ratio"
    v1_weight=$((100 - v2_weight))

    echo "Target v1 traffic weight: ${v1_weight}%"
    echo "Target v2 traffic weight: ${v2_weight}%"

    # Verify that the Envoy configuration file exists.
    if [ ! -f "$ENVOY_CONFIG" ]; then
        echo "Error: Envoy configuration file not found."
        return 1
    fi

    # Update the routing weights in the Envoy configuration file.
    python3 - "$ENVOY_CONFIG" "$v1_weight" "$v2_weight" <<'PY'
import sys
import re
from pathlib import Path

config_path = Path(sys.argv[1])
v1_weight = int(sys.argv[2])
v2_weight = int(sys.argv[3])

config = config_path.read_text()

for cluster, weight in [
    ("checkout_v1", v1_weight),
    ("checkout_v2", v2_weight),
]:
    pattern = rf"(- name: {cluster}[ \t]*\n[ \t]*weight: )[0-9]+"

    config, count = re.subn(
        pattern,
        lambda match: match.group(1) + str(weight),
        config,
    )

    if count != 1:
        raise RuntimeError(f"Expected exactly one weight for {cluster}")

config_path.write_text(config)
PY

    echo "Envoy routing weights updated successfully."

    reload_envoy_configuration
}


# Enable or disable fault injection for Checkout v2.
set_fault_injection() {
    local mode="${1:-}"
    local percentage

    # Determine the fault injection percentage.
    case "$mode" in
        enable)
            percentage=100
            ;;
        disable)
            percentage=0
            ;;
        *)
            echo "Error: Unsupported fault injection mode: $mode"
            return 1
            ;;
    esac

    echo "Target v2 fault injection percentage: ${percentage}%"

    # Verify that the Envoy configuration file exists.
    if [ ! -f "$ENVOY_CONFIG" ]; then
        echo "Error: Envoy configuration file not found."
        return 1
    fi

    # Update only the v2-specific fault injection percentage.
    python3 - "$ENVOY_CONFIG" "$percentage" <<'PY'
import sys
import re
from pathlib import Path

config_path = Path(sys.argv[1])
percentage = int(sys.argv[2])

config = config_path.read_text()

pattern = (
    r"(- name: checkout_v2[ \t]*\n"
    r"[ \t]*weight: [0-9]+\s*\n"
    r"(?:[ \t]*#[^\n]*\n|[ \t]*\n)*"
    r"[ \t]*typed_per_filter_config:\n"
    r"[ \t]*envoy\.filters\.http\.fault:\n"
    r"[ \t]*\"@type\": [^\n]+\n"
    r"[ \t]*abort:\n"
    r"[ \t]*grpc_status: 14\n"
    r"[ \t]*percentage:\n"
    r"[ \t]*numerator: )[0-9]+"
)

config, count = re.subn(
    pattern,
    lambda match: match.group(1) + str(percentage),
    config,
)

if count != 1:
    raise RuntimeError("Expected exactly one v2 fault configuration")

config_path.write_text(config)
PY

    echo "Fault injection configuration updated successfully."
}


# Apply the updated Envoy configuration and reload routing.
reload_envoy_configuration() {
    echo "Updating Envoy ConfigMap..."

    # Apply the updated configuration to Kubernetes.
    kubectl -n "$NAMESPACE" create configmap "$ENVOY_CONFIGMAP" \
        --from-file=envoy.yaml="$ENVOY_CONFIG" \
        --dry-run=client -o yaml \
        | kubectl -n "$NAMESPACE" apply -f -

    echo "Restarting Envoy..."

    # Restart Envoy to load the updated static configuration.
    kubectl -n "$NAMESPACE" rollout restart deployment "$ENVOY_DEPLOYMENT"

    kubectl -n "$NAMESPACE" rollout status deployment "$ENVOY_DEPLOYMENT" \
        --timeout="$ROLLOUT_TIMEOUT"

    echo "Restarting Frontend..."

    # Re-establish the frontend gRPC connection.
    kubectl -n "$NAMESPACE" rollout restart deployment "$FRONTEND_DEPLOYMENT"

    kubectl -n "$NAMESPACE" rollout status deployment "$FRONTEND_DEPLOYMENT" \
        --timeout="$ROLLOUT_TIMEOUT"

    echo "Envoy configuration reloaded successfully."
}


# Display the current deployment and Envoy routing status.
show_status() {
    echo "===== Deployment Status ====="

    kubectl -n "$NAMESPACE" get deployments \
        "$V1_DEPLOYMENT" \
        "$V2_DEPLOYMENT" \
        "$ENVOY_DEPLOYMENT" \
        "$FRONTEND_DEPLOYMENT" \
        "$LOADGENERATOR_DEPLOYMENT"

    echo "===== Service Selector ====="

    kubectl -n "$NAMESPACE" get service "$CHECKOUT_SERVICE" \
        -o jsonpath='{.spec.selector}{"\n"}'

    echo "===== Envoy Routing Weights (Mounted Configuration) ====="

    kubectl -n "$NAMESPACE" exec deployment/"$ENVOY_DEPLOYMENT" -- \
        cat /etc/envoy/envoy.yaml | grep -A 6 weighted_clusters
    
    echo "===== Fault Injection Configuration ====="

    kubectl -n "$NAMESPACE" exec deployment/"$ENVOY_DEPLOYMENT" -- \
        cat /etc/envoy/envoy.yaml | grep -B 3 -A 1 'numerator:'

    echo "===== Service Endpoints ====="

    kubectl -n "$NAMESPACE" get endpointslice \
        -l 'kubernetes.io/service-name in (checkoutservice,checkoutservice-v1,checkoutservice-v2)' \
        -o wide
}


# Verify the Kubernetes context and load generator status.
check_safety() {
    local operation="${1:-normal}"
    local current_context
    local loadgenerator_replicas

    # Verify that the expected GKE cluster is selected.
    current_context=$(kubectl config current-context)

    if [ "$current_context" != "$EXPECTED_CONTEXT" ]; then
        echo "Error: Unexpected Kubernetes context: $current_context"
        return 1
    fi

    # Allow emergency rollback while the load generator is running.
    if [ "$operation" = "rollback" ]; then
        echo "Emergency rollback safety check passed."
        return 0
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


# Initialize the existing Envoy canary environment.
initialize_canary() {
    check_safety
    check_envoy_selector

    # Verify that both checkout deployments are ready.
    kubectl -n "$NAMESPACE" rollout status deployment "$V1_DEPLOYMENT" \
        --timeout="$ROLLOUT_TIMEOUT"

    kubectl -n "$NAMESPACE" rollout status deployment "$V2_DEPLOYMENT" \
        --timeout="$ROLLOUT_TIMEOUT"

    # Disable fault injection before restoring traffic.
    set_fault_injection disable

    # Restore all routing weights to Checkout v1.
    set_traffic_ratio 0

    show_status
}


# Verify that the checkout service routes traffic through Envoy.
check_envoy_selector() {
    local current_selector
    local expected_selector

    current_selector=$(kubectl -n "$NAMESPACE" \
        get service "$CHECKOUT_SERVICE" \
        -o jsonpath='{.spec.selector}')

    expected_selector="{\"app\":\"${ENVOY_DEPLOYMENT}\"}"

    if [ "$current_selector" != "$expected_selector" ]; then
        echo "Error: Checkout service is not pointing to Envoy."
        return 1
    fi

    echo "Envoy service selector verified."
}


# Restore all checkout traffic to v1 through Envoy.
rollback_to_v1() {
    echo "Rolling back to Checkout v1..."

    # Verify that checkout traffic is routed through Envoy.
    check_envoy_selector

    # Ensure that Checkout v1 is available.
    kubectl -n "$NAMESPACE" scale deployment "$V1_DEPLOYMENT" \
        --replicas=1

    kubectl -n "$NAMESPACE" rollout status deployment "$V1_DEPLOYMENT" \
        --timeout="$ROLLOUT_TIMEOUT"

    # Ensure fault injection is disabled during initialization.
    set_fault_injection disable

    # Initialize routing with all traffic directed to v1.
    set_traffic_ratio 0

    echo "Rollback configuration applied."
}


# Process the command provided by the user.
case "${1:-}" in
    init)
        initialize_canary
        ;;

    status)
        check_safety rollback
        show_status
        ;;

    set)
        check_safety
        check_envoy_selector

        # Only allow predefined intermediate canary ratios.
        case "${2:-}" in
            10|25|50)
                set_traffic_ratio "$2"
                ;;
            *)
                echo "Supported canary ratios: 10, 25, 50."
                echo "Use promote for 100% or rollback for 0%."
                exit 1
                ;;
        esac

        show_status
        ;;

    promote)
        check_safety
        check_envoy_selector

        # Require manual confirmation before full promotion.
        echo "Full promotion requires all evaluation criteria to pass."
        read -r -p "Have all criteria passed? (yes/no): " confirmation

        if [ "$confirmation" != "yes" ]; then
            echo "Promotion cancelled."
            exit 1
        fi

        # Disable experimental faults before full promotion.
        set_fault_injection disable

        set_traffic_ratio 100
        show_status
        ;;
    
    fault)
        check_safety
        check_envoy_selector

        # Enable or disable fault injection for Checkout v2.
        case "${2:-}" in
            enable|disable)
                set_fault_injection "$2"
                reload_envoy_configuration
                ;;
            *)
                echo "Supported fault modes: enable, disable."
                exit 1
                ;;
        esac

        show_status
        ;;

    rollback)
        check_safety rollback
        rollback_to_v1
        show_status
        ;;

    *)
        echo "Usage: $0 {init|status|set <ratio>|promote|fault <enable|disable>|rollback}"
        echo "Supported intermediate ratios: 10, 25, 50."
        exit 1
        ;;
esac