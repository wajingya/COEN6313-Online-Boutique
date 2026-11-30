import json
from pathlib import Path


# Resolve the experiment results directory.
RESULTS_DIR = Path(__file__).resolve().parent / "results"

# Define the experiments containing Checkout v2 model usage.
EXPERIMENTS = [
    "EXP-02-v2-baseline",
    "EXP-03-envoy-10-percent-canary",
    "EXP-04-envoy-25-percent-canary",
    "EXP-05-envoy-50-percent-canary",
    "EXP-06-envoy-100-percent-canary",
]


# Gemini 3.8 Flash introductory pricing (USD per million tokens).
# Valid through December 31, 2026.
# Assumes standard global endpoint pricing.
INPUT_TOKEN_PRICE = 0.75
CACHED_TOKEN_PRICE = 0.075
OUTPUT_TOKEN_PRICE = 3.75
THINKING_TOKEN_PRICE = 3.75

TOKENS_PER_MILLION = 1_000_000


# Estimated daily shared infrastructure cost (CAD).
DAILY_INFRASTRUCTURE_COST_CAD = 3.70

# Fixed workload duration for each performance experiment.
EXPERIMENT_DURATION_MINUTES = 5
MINUTES_PER_DAY = 24 * 60

# Assumed USD-to-CAD exchange rate for cost estimation.
USD_TO_CAD = 1.40


# Extract model usage and request statistics from checkout logs.
def extract_usage(log_path):
    stats = {
        "total_requests": 0,
        "successful_requests": 0,
        "failed_requests": 0,
        "api_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "thinking_tokens": 0,
        "cached_tokens": 0,
        "total_tokens": 0,
    }

    models = set()

    with log_path.open() as file:
        for line in file:
            # Remove the Kubernetes timestamp prefix.
            _, separator, payload = line.partition(" ")

            if not separator:
                continue

            try:
                record = json.loads(payload)
            except json.JSONDecodeError:
                continue

            if not isinstance(record, dict):
                continue

            event = record.get("event")

            # Count completed checkout requests.
            if event == "checkout_request_completed":
                stats["total_requests"] += 1

                if record.get("status") == "OK":
                    stats["successful_requests"] += 1
                else:
                    stats["failed_requests"] += 1

            # Aggregate model API calls and token usage.
            elif event == "gemini_model_usage":
                models.add(record.get("model", "unknown"))

                for field in [
                    "api_calls",
                    "input_tokens",
                    "output_tokens",
                    "thinking_tokens",
                    "cached_tokens",
                    "total_tokens",
                ]:
                    stats[field] += record.get(field) or 0

    stats["models"] = sorted(models)

    return stats


# Estimate model usage cost based on token consumption.
def calculate_model_cost(stats):
    cached_tokens = stats["cached_tokens"]

    # Cached tokens are included in the input token count.
    uncached_tokens = stats["input_tokens"] - cached_tokens

    input_cost = (
        uncached_tokens * INPUT_TOKEN_PRICE
        / TOKENS_PER_MILLION
    )

    cached_cost = (
        cached_tokens * CACHED_TOKEN_PRICE
        / TOKENS_PER_MILLION
    )

    output_cost = (
        stats["output_tokens"] * OUTPUT_TOKEN_PRICE
        / TOKENS_PER_MILLION
    )

    thinking_cost = (
        stats["thinking_tokens"] * THINKING_TOKEN_PRICE
        / TOKENS_PER_MILLION
    )

    total_cost = (
        input_cost
        + cached_cost
        + output_cost
        + thinking_cost
    )

    total_requests = stats["total_requests"]

    cost_per_request = (
        total_cost / total_requests
        if total_requests > 0
        else None
    )

    return {
        "input_cost_usd": round(input_cost, 6),
        "cached_cost_usd": round(cached_cost, 6),
        "output_cost_usd": round(output_cost, 6),
        "thinking_cost_usd": round(thinking_cost, 6),
        "total_model_cost_usd": round(total_cost, 6),
        "model_cost_per_request_usd": (
            round(cost_per_request, 6)
            if cost_per_request is not None
            else None
        ),
    }


# Estimate shared infrastructure cost for one experiment.
def calculate_infrastructure_cost():
    return (
        DAILY_INFRASTRUCTURE_COST_CAD
        * EXPERIMENT_DURATION_MINUTES
        / MINUTES_PER_DAY
    )


# Extract and display statistics for each experiment.
def main():
    for experiment in EXPERIMENTS:
        log_path = RESULTS_DIR / experiment / "checkout-v2.log"

        if not log_path.exists():
            raise FileNotFoundError(log_path)

        stats = extract_usage(log_path)

        # Calculate and include estimated model costs.
        cost_stats = calculate_model_cost(stats)
        stats.update(cost_stats)

        print(f"\n===== {experiment} =====")
        print(json.dumps(stats, indent=4))

    # Compare the estimated total costs of v1 and v2.
    infrastructure_cost = calculate_infrastructure_cost()

    v2_stats = extract_usage(
        RESULTS_DIR / "EXP-02-v2-baseline" / "checkout-v2.log"
    )

    v2_model_cost = calculate_model_cost(v2_stats)

    v1_total_cost = infrastructure_cost

    v2_total_cost = (
        infrastructure_cost
        + v2_model_cost["total_model_cost_usd"] * USD_TO_CAD
    )

    # Use the observed client request counts from Locust.
    v1_requests = 26
    v2_requests = 15

    print("\n===== V1 vs. V2 Cost Comparison (CAD) =====")

    print(f"V1 Total Cost: {v1_total_cost:.6f}")
    print(f"V2 Total Cost: {v2_total_cost:.6f}")

    print(f"V1 Cost per Request: {v1_total_cost / v1_requests:.6f}")
    print(f"V2 Cost per Request: {v2_total_cost / v2_requests:.6f}")


if __name__ == "__main__":
    main()