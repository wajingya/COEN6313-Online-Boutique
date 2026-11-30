import json
import subprocess
from pathlib import Path


# Kubernetes monitoring configuration.
NAMESPACE = "default"
EXPECTED_CONTEXT = (
    "gke_coen6313-onlineboutique-2026_"
    "us-central1_online-boutique-cluster"
)
ENVOY_DEPLOYMENT = "checkout-envoy"

# Identify checkout request access logs.
CHECKOUT_EVENT = "checkout_proxy_request"
CHECKOUT_PATH = "/hipstershop.CheckoutService/PlaceOrder"

# Maximum acceptable checkout error rate.
ERROR_RATE_THRESHOLD = 0.01

# Resolve the canary controller path.
SCRIPT_DIR = Path(__file__).resolve().parent
CONTROLLER_PATH = SCRIPT_DIR / "canary_controller.sh"


# Parse and filter Envoy checkout access logs.
def parse_checkout_log(line):
    try:
        record = json.loads(line)
    except json.JSONDecodeError:
        return None

    if not isinstance(record, dict):
        return None

    # Ignore unrelated Envoy log events.
    if record.get("event") != CHECKOUT_EVENT:
        return None

    # Only evaluate PlaceOrder requests.
    if record.get("path") != CHECKOUT_PATH:
        return None

    return record


# Determine whether a checkout request has failed.
def is_failed_request(record):
    return (
        record.get("grpc_status") != 0
        or record.get("http_status") != 200
    )


# Calculate the observed checkout error rate.
def calculate_error_rate(total_requests, failed_requests):
    if total_requests == 0:
        return 0.0

    return failed_requests / total_requests


# Determine whether the error rate violates the rollback criterion.
def should_rollback(total_requests, failed_requests):
    if total_requests == 0:
        return False

    error_rate = calculate_error_rate(
        total_requests,
        failed_requests,
    )

    return error_rate > ERROR_RATE_THRESHOLD


# Execute the canary controller to restore traffic to v1.
def execute_rollback():
    print("Error rate threshold violated.", flush=True)
    print("Triggering automatic rollback...", flush=True)

    subprocess.run(
        ["bash", str(CONTROLLER_PATH), "rollback"],
        check=True,
    )

    print("Automatic rollback completed.", flush=True)


# Monitor checkout requests and evaluate the rollback criterion.
def monitor_checkout():
    total_requests = 0
    failed_requests = 0

    # Verify the Kubernetes context before monitoring.
    current_context = subprocess.check_output(
        ["kubectl", "config", "current-context"],
        text=True,
    ).strip()

    if current_context != EXPECTED_CONTEXT:
        raise RuntimeError(
            f"Unexpected Kubernetes context: {current_context}"
        )

    # Stream new Envoy access logs.
    command = [
        "kubectl",
        "--context", EXPECTED_CONTEXT,
        "-n", NAMESPACE,
        "logs",
        "-f",
        f"deployment/{ENVOY_DEPLOYMENT}",
        "--tail=0",
    ]

    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        text=True,
        bufsize=1,
    )

    print("Checkout error rate monitor started.", flush=True)
    print("Error rate threshold: 1%", flush=True)

    try:
        for line in process.stdout:
            record = parse_checkout_log(line)

            if record is None:
                continue

            # Update request counters.
            total_requests += 1

            if is_failed_request(record):
                failed_requests += 1

            error_rate = calculate_error_rate(
                total_requests,
                failed_requests,
            )

            # Display the current monitoring results.
            print(
                f"Total={total_requests} | "
                f"Failed={failed_requests} | "
                f"Error Rate={error_rate:.2%}",
                flush=True,
            )

            # Trigger rollback when the criterion is violated.
            if should_rollback(total_requests, failed_requests):
                execute_rollback()
                return

        raise RuntimeError("Envoy log stream ended unexpectedly.")

    finally:
        # Stop the log streaming process.
        if process.poll() is None:
            process.terminate()
        process.wait()


# Start the automatic rollback monitor.
if __name__ == "__main__":
    monitor_checkout()