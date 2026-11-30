from pathlib import Path

import matplotlib.pyplot as plt


# Resolve the experiment and figure directories.
SCRIPT_DIR = Path(__file__).resolve().parent
RESULTS_DIR = SCRIPT_DIR / "results"
FIGURES_DIR = SCRIPT_DIR / "figures"


# Create the figure output directory if it does not exist.
FIGURES_DIR.mkdir(parents=True, exist_ok=True)


# Define consistent colors for experimental visualization.
COLOR_V1 = "#4477AA"
COLOR_V2 = "#EE7733"
COLOR_TARGET = "#999999"
COLOR_THRESHOLD = "#CC3311"
COLOR_SUCCESS = "#228833"
COLOR_FAILURE = "#CC3311"


# Configure a consistent academic plotting style.
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.titlesize": 12,
    "axes.labelsize": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "axes.axisbelow": True,
    "grid.color": "#DDDDDD",
    "grid.linestyle": "--",
    "grid.linewidth": 0.6,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.dpi": 300,
})


# Save each figure in both PNG and PDF formats.
def save_figure(fig, filename):
    png_path = FIGURES_DIR / f"{filename}.png"
    pdf_path = FIGURES_DIR / f"{filename}.pdf"

    fig.savefig(png_path, dpi=300, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")

    plt.close(fig)

    print(f"Saved: {png_path}")
    print(f"Saved: {pdf_path}")


# ============================================================
# Figure 3: Baseline Performance Comparison
# ============================================================

def plot_baseline_performance():
    """Compare the client-side performance of Checkout v1 and v2."""

    # Source:
    # results/EXP-01-v1-baseline/locust.log
    # results/EXP-02-v2-baseline/locust.log

    # Store the verified baseline latency values in seconds.
    latency_metrics = ["Mean", "Median", "P95"]

    latency_v1 = [0.057, 0.048, 0.110]
    latency_v2 = [16.320, 16.000, 21.000]

    # Calculate the client-side checkout error rates.
    error_rate_v1 = 0 / 26 * 100
    error_rate_v2 = 1 / 15 * 100

    # Store the checkout and overall HTTP throughput values.
    throughput_metrics = ["Checkout", "Overall HTTP"]

    throughput_v1 = [0.09, 2.16]
    throughput_v2 = [0.05, 1.91]

    # Create a figure containing three horizontal subplots.
    fig, axes = plt.subplots(
        1, 3,
        figsize=(12, 3.8)
    )

    # Define the width of each grouped bar.
    bar_width = 0.32

    # --------------------------------------------------------
    # (a) Checkout Response Latency
    # --------------------------------------------------------

    ax = axes[0]

    x = list(range(len(latency_metrics)))

    bars_v1 = ax.bar(
        [i - bar_width / 2 for i in x],
        latency_v1,
        width=bar_width,
        color=COLOR_V1,
        label="Checkout v1"
    )

    bars_v2 = ax.bar(
        [i + bar_width / 2 for i in x],
        latency_v2,
        width=bar_width,
        color=COLOR_V2,
        label="Checkout v2"
    )

    # Display the measured latency above each bar.
    ax.bar_label(bars_v1, fmt="%.3f", padding=3, fontsize=9)
    # ax.bar_label(bars_v2, fmt="%.2f", padding=3, fontsize=9)
    ax.bar_label(
        bars_v2,
        fmt="%.2f",
        padding=3,
        fontsize=9,
        bbox=dict(
            facecolor="white",
            edgecolor="none",
            pad=1
        )
    )

    # Display the P95 latency acceptance threshold.
    ax.axhline(
        y=30,
        color=COLOR_THRESHOLD,
        linestyle="--",
        linewidth=1.2
    )

    ax.text(
        0.02, 42,
        "P95 threshold: 30 s",
        transform=ax.get_yaxis_transform(),
        ha="left",
        fontsize=9,
        color=COLOR_THRESHOLD
    )

    # Use a logarithmic scale to visualize latency differences
    # across multiple orders of magnitude.
    ax.set_yscale("log")
    ax.set_title("(a) Checkout Latency")
    ax.set_ylabel("Latency (s, log scale)")
    ax.set_xticks(x, latency_metrics)
    ax.set_ylim(0.01, 100)
    ax.grid(axis="y", which="major")

    # --------------------------------------------------------
    # (b) Client-side Checkout Error Rate
    # --------------------------------------------------------

    ax = axes[1]

    bars = ax.bar(
        ["v1", "v2"],
        [error_rate_v1, error_rate_v2],
        color=[COLOR_V1, COLOR_V2],
        width=0.45
    )

    # Display the percentage above each bar.
    ax.bar_label(
        bars,
        fmt="%.2f%%",
        padding=4,
        fontsize=10
    )

    # Display the maximum acceptable error rate.
    ax.axhline(
        y=1,
        color=COLOR_THRESHOLD,
        linestyle="--",
        linewidth=1.2
    )

    ax.text(
        0.02, 1.15,
        "Threshold: 1%",
        transform=ax.get_yaxis_transform(),
        ha="left",
        fontsize=9,
        color=COLOR_THRESHOLD
    )

    ax.set_title("(b) Checkout Error Rate")
    ax.set_ylabel("Error Rate (%)")
    ax.set_ylim(0, 8)
    ax.grid(axis="y")

    # --------------------------------------------------------
    # (c) Request Throughput
    # --------------------------------------------------------

    ax = axes[2]

    x = list(range(len(throughput_metrics)))

    bars_v1 = ax.bar(
        [i - bar_width / 2 for i in x],
        throughput_v1,
        width=bar_width,
        color=COLOR_V1,
        label="Checkout v1"
    )

    bars_v2 = ax.bar(
        [i + bar_width / 2 for i in x],
        throughput_v2,
        width=bar_width,
        color=COLOR_V2,
        label="Checkout v2"
    )

    # Display the measured throughput above each bar.
    ax.bar_label(bars_v1, fmt="%.2f", padding=3, fontsize=9)
    ax.bar_label(bars_v2, fmt="%.2f", padding=3, fontsize=9)

    ax.set_title("(c) Request Throughput")
    ax.set_ylabel("Requests/s")
    ax.set_xticks(x, throughput_metrics)
    ax.set_ylim(0, 2.6)
    ax.grid(axis="y")

    # --------------------------------------------------------
    # Shared Legend and Figure Layout
    # --------------------------------------------------------

    # Retrieve the legend entries from the first subplot.
    handles, labels = axes[0].get_legend_handles_labels()

    # Create a shared legend above all three subplots.
    fig.legend(
        handles,
        labels,
        loc="upper center",
        ncol=2,
        frameon=False
    )

    # Reserve sufficient space for the shared legend.
    fig.tight_layout(rect=[0, 0, 1, 0.88])

    # Save the figure in both PNG and PDF formats.
    save_figure(fig, "baseline_performance")


# ============================================================
# Figure 4: Canary Traffic Distribution
# ============================================================

def plot_canary_traffic_distribution():
    """Compare configured and observed Checkout v2 traffic."""

    # Define the configured Checkout v2 traffic percentages.
    target_traffic = [10, 25, 50, 100]

    # Store the recorded server-side request completion counts
    # from EXP-03, EXP-04, EXP-05, and EXP-06.
    v1_counts = [28, 15, 7, 0]
    v2_counts = [4, 8, 15, 27]

    # Calculate the total request count for each experiment.
    total_counts = [
        v1 + v2
        for v1, v2 in zip(v1_counts, v2_counts)
    ]

    # Calculate the observed Checkout v2 traffic percentages.
    observed_traffic = [
        v2 / total * 100
        for v2, total in zip(v2_counts, total_counts)
    ]

    # Create a single-panel figure.
    fig, ax = plt.subplots(figsize=(7, 4.2))

    x = list(range(len(target_traffic)))
    bar_width = 0.34

    # Plot the configured target traffic percentages.
    bars_target = ax.bar(
        [i - bar_width / 2 for i in x],
        target_traffic,
        width=bar_width,
        color=COLOR_TARGET,
        label="Target v2 Traffic"
    )

    # Plot the observed traffic percentages.
    bars_observed = ax.bar(
        [i + bar_width / 2 for i in x],
        observed_traffic,
        width=bar_width,
        color=COLOR_V2,
        label="Observed v2 Traffic"
    )

    # Display the configured traffic percentages.
    ax.bar_label(
        bars_target,
        fmt="%.0f%%",
        padding=4,
        fontsize=9
    )

    # Format the observed percentages for readability.
    observed_labels = [
        f"{value:.2f}".rstrip("0").rstrip(".") + "%"
        for value in observed_traffic
    ]

    # Display the observed traffic percentages.
    ax.bar_label(
        bars_observed,
        labels=observed_labels,
        padding=4,
        fontsize=9
    )

    # Include the total request count for each canary stage.
    stage_labels = [
        f"{target}%\n(n = {total})"
        for target, total in zip(
            target_traffic,
            total_counts
        )
    ]

    # Configure the axis labels and tick positions.
    ax.set_xlabel("Configured Canary Stage")
    ax.set_ylabel("Checkout v2 Traffic (%)")
    ax.set_xticks(x, stage_labels)

    # Reserve additional space above the 100% bars.
    ax.set_ylim(0, 115)
    ax.set_yticks(range(0, 101, 20))

    # Display horizontal grid lines.
    ax.grid(axis="y")

    # Place the legend above the plotting area.
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, 1.15),
        ncol=2,
        frameon=False
    )

    # Adjust the figure layout.
    fig.tight_layout()

    # Save the figure in both PNG and PDF formats.
    save_figure(fig, "canary_traffic_distribution")


# ============================================================
# Figure 5: Canary Operational Performance
# ============================================================

def plot_canary_operational_performance():
    """Compare operational performance across canary stages."""

    # Define the configured Checkout v2 traffic percentages.
    stages = ["10%", "25%", "50%", "100%"]
    x = list(range(len(stages)))

    # Store the client-side latency measurements in seconds.
    # Source: Locust logs from EXP-03 to EXP-06.
    mean_latency = [2.194, 6.204, 11.455, 16.928]
    median_latency = [0.051, 0.091, 14.000, 16.000]
    p95_latency = [18, 20, 20, 25]

    # Store the client-side checkout request counts.
    client_requests = [32, 23, 22, 24]
    client_failures = [1, 0, 1, 3]

    # Store the Checkout v2 server-side completion counts.
    server_requests = [4, 8, 15, 27]
    server_failures = [1, 0, 1, 4]

    # Calculate the client-side checkout error rates.
    client_error_rates = [
        failed / total * 100
        for failed, total in zip(
            client_failures,
            client_requests
        )
    ]

    # Calculate the Checkout v2 server-side error rates.
    server_error_rates = [
        failed / total * 100
        for failed, total in zip(
            server_failures,
            server_requests
        )
    ]

    # Store the checkout and overall HTTP throughput values.
    checkout_throughput = [0.11, 0.08, 0.07, 0.08]
    overall_throughput = [2.24, 2.00, 1.95, 1.94]

    # Create three horizontal subplots.
    fig, axes = plt.subplots(
        1, 3,
        figsize=(12, 4.2)
    )

    # --------------------------------------------------------
    # (a) Checkout Response Latency
    # --------------------------------------------------------

    ax = axes[0]

    # Plot the mean checkout response latency.
    ax.plot(
        x,
        mean_latency,
        color=COLOR_V1,
        marker="o",
        linewidth=1.8,
        markersize=5,
        label="Mean"
    )

    # Plot the median checkout response latency.
    ax.plot(
        x,
        median_latency,
        color=COLOR_SUCCESS,
        marker="s",
        linewidth=1.8,
        markersize=5,
        label="Median"
    )

    # Plot the P95 checkout response latency.
    ax.plot(
        x,
        p95_latency,
        color=COLOR_V2,
        marker="^",
        linewidth=1.8,
        markersize=5,
        label="P95"
    )

    # Display the P95 latency acceptance threshold.
    ax.axhline(
        y=30,
        color=COLOR_THRESHOLD,
        linestyle="--",
        linewidth=1.2,
        label="P95 Threshold"
    )

    # Configure the latency subplot.
    ax.set_title("(a) Checkout Latency")
    ax.set_ylabel("Latency (s)")
    ax.set_xlabel("Canary Stage")
    ax.set_xticks(x, stages)
    ax.set_ylim(0, 35)
    ax.grid(axis="y")

    # Place the legend above the plotting area.
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=2,
        frameon=False,
        fontsize=9
    )

    # --------------------------------------------------------
    # (b) Checkout Error Rate
    # --------------------------------------------------------

    ax = axes[1]

    # Plot the client-side checkout error rates.
    ax.plot(
        x,
        client_error_rates,
        color=COLOR_V1,
        marker="o",
        linewidth=1.8,
        markersize=5,
        label="Client-side"
    )

    # Plot the Checkout v2 server-side error rates.
    ax.plot(
        x,
        server_error_rates,
        color=COLOR_V2,
        marker="s",
        linewidth=1.8,
        markersize=5,
        label="v2 Server-side"
    )

    # Display the availability acceptance threshold.
    ax.axhline(
        y=1,
        color=COLOR_THRESHOLD,
        linestyle="--",
        linewidth=1.2,
        label="Threshold (1%)"
    )

    # Configure the error rate subplot.
    ax.set_title("(b) Checkout Error Rate")
    ax.set_ylabel("Error Rate (%)")
    ax.set_xlabel("Canary Stage")
    ax.set_xticks(x, stages)
    ax.set_ylim(-1, 30)
    ax.grid(axis="y")

    # Place the legend above the plotting area.
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=2,
        frameon=False,
        fontsize=9
    )

    # --------------------------------------------------------
    # (c) Request Throughput
    # --------------------------------------------------------

    ax = axes[2]

    # Plot the checkout request throughput.
    ax.plot(
        x,
        checkout_throughput,
        color=COLOR_V1,
        marker="o",
        linewidth=1.8,
        markersize=5,
        label="Checkout"
    )

    # Plot the overall HTTP request throughput.
    ax.plot(
        x,
        overall_throughput,
        color=COLOR_V2,
        marker="s",
        linewidth=1.8,
        markersize=5,
        label="Overall HTTP"
    )

    # Configure the throughput subplot.
    ax.set_title("(c) Request Throughput")
    ax.set_ylabel("Requests/s")
    ax.set_xlabel("Canary Stage")
    ax.set_xticks(x, stages)
    ax.set_ylim(0, 2.6)
    ax.grid(axis="y")

    # Place the legend above the plotting area.
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=2,
        frameon=False,
        fontsize=9
    )

    # Explicitly position titles above the legends.
    for ax in axes:
        ax.set_title(ax.get_title(), y=1.24, pad=0)

    # Reserve sufficient space for titles and legends.
    fig.subplots_adjust(
        left=0.07,
        right=0.98,
        bottom=0.15,
        top=0.75,
        wspace=0.35
    )

    # Save the figure in both PNG and PDF formats.
    save_figure(fig, "canary_operational_performance")


# ============================================================
# Figure 6: Application-level Evaluation
# ============================================================

def plot_application_level_evaluation():
    """Visualize execution outcomes and application-level evaluation."""

    # Define the experiments involving Checkout v2.
    experiments = [
        "EXP-02",
        "EXP-03",
        "EXP-04",
        "EXP-05",
        "EXP-06"
    ]

    # Store the successful and failed server-side request counts.
    successful_counts = [16, 3, 8, 14, 23]
    failed_counts = [2, 1, 0, 1, 4]

    # Calculate the total request completions for each experiment.
    total_counts = [
        successful + failed
        for successful, failed in zip(
            successful_counts,
            failed_counts
        )
    ]

    # Calculate the aggregate request completion count.
    total_completions = sum(total_counts)

    # Store the number of application-level evaluation records.
    evaluated_counts = [16, 3, 8, 14, 23]
    total_evaluated = sum(evaluated_counts)

    # Store the aggregate application-level evaluation results.
    evaluation_metrics = [
        "Correctness",
        "Consistency",
        "DU Coverage"
    ]

    evaluation_rates = [100, 100, 100]

    # Create two horizontal subplots.
    fig, axes = plt.subplots(
        1, 2,
        figsize=(10, 4.2)
    )

    # --------------------------------------------------------
    # (a) Checkout v2 Execution Outcomes
    # --------------------------------------------------------

    ax = axes[0]

    x = list(range(len(experiments)))

    # Plot the successful request completions.
    bars_success = ax.bar(
        x,
        successful_counts,
        width=0.6,
        color=COLOR_SUCCESS,
        label="Successful"
    )

    # Stack the failed request completions above successful ones.
    bars_failure = ax.bar(
        x,
        failed_counts,
        bottom=successful_counts,
        width=0.6,
        color=COLOR_FAILURE,
        label="Failed"
    )

    # Display the successful request counts inside the bars.
    ax.bar_label(
        bars_success,
        label_type="center",
        color="white",
        fontsize=10
    )

    # Display non-zero failure counts inside the failed segments.
    failure_labels = [
        str(count) if count > 0 else ""
        for count in failed_counts
    ]

    ax.bar_label(
        bars_failure,
        labels=failure_labels,
        label_type="center",
        color="white",
        fontsize=9
    )

    # Display the total completion count above each stacked bar.
    ax.bar_label(
        bars_failure,
        labels=[str(count) for count in total_counts],
        label_type="edge",
        padding=4,
        fontsize=10
    )

    # Configure the execution outcomes subplot.
    ax.set_title(
        "(a) Checkout v2 Execution Outcomes",
        y=1.20,
        pad=0
    )

    ax.set_ylabel("Request Completions")
    ax.set_xlabel("Experiment")
    ax.set_xticks(x, experiments)
    ax.set_ylim(0, 32)
    ax.grid(axis="y")

    # Place the legend between the title and plotting area.
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=2,
        frameon=False,
        fontsize=9
    )

    # --------------------------------------------------------
    # (b) Application-level Evaluation
    # --------------------------------------------------------

    ax = axes[1]

    # Plot the aggregate evaluation rates.
    bars = ax.bar(
        evaluation_metrics,
        evaluation_rates,
        width=0.55,
        color=[
            COLOR_V1,
            COLOR_V2,
            COLOR_SUCCESS
        ]
    )

    # Display the evaluation percentages above each bar.
    ax.bar_label(
        bars,
        fmt="%.0f%%",
        padding=4,
        fontsize=10
    )

    # Configure the application-level evaluation subplot.
    ax.set_title(
        "(b) Application-level Evaluation",
        y=1.20,
        pad=0
    )

    ax.set_ylabel("Evaluation Rate (%)")
    ax.set_ylim(0, 115)
    ax.set_yticks(range(0, 101, 20))
    ax.grid(axis="y")

    # Explicitly indicate the scope of the evaluation results.
    ax.text(
        0.5,
        1.07,
        f"{total_evaluated} evaluated executions / "
        f"{total_completions} completions",
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        fontsize=9
    )

    # Reserve sufficient space for titles and annotations.
    fig.subplots_adjust(
        left=0.08,
        right=0.98,
        bottom=0.15,
        top=0.75,
        wspace=0.32
    )

    # Save the figure in both PNG and PDF formats.
    save_figure(fig, "application_level_evaluation")


# ============================================================
# Figure 7: LLM Resource Consumption
# ============================================================

def plot_llm_resource_consumption():
    """Visualize total and normalized LLM resource consumption."""

    # Define the configured Checkout v2 traffic percentages.
    stages = ["10%", "25%", "50%", "100%"]
    x = list(range(len(stages)))

    # Store the Checkout v2 server-side completion counts.
    request_counts = [4, 8, 15, 27]

    # Store the recorded model usage data.
    # Source: results/model-usage-summary.txt
    api_calls = [19, 40, 70, 126]

    input_tokens = [20243, 43309, 75216, 140398]
    output_tokens = [3101, 6593, 11915, 22270]
    thinking_tokens = [4342, 9513, 16654, 32369]

    # Calculate the total token consumption.
    total_tokens = [
        input_count + output_count + thinking_count
        for input_count, output_count, thinking_count
        in zip(
            input_tokens,
            output_tokens,
            thinking_tokens
        )
    ]

    # Calculate the average API calls per request completion.
    calls_per_request = [
        calls / requests
        for calls, requests in zip(
            api_calls,
            request_counts
        )
    ]

    # Calculate the average tokens per request completion.
    tokens_per_request = [
        tokens / requests
        for tokens, requests in zip(
            total_tokens,
            request_counts
        )
    ]

    # Create four subplots in a two-by-two layout.
    fig, axes = plt.subplots(
        2, 2,
        figsize=(10, 7.5)
    )

    # --------------------------------------------------------
    # (a) Total API Calls
    # --------------------------------------------------------

    ax = axes[0, 0]

    bars = ax.bar(
        x,
        api_calls,
        width=0.55,
        color=COLOR_V2
    )

    # Display the total number of model API calls.
    ax.bar_label(
        bars,
        fmt="%d",
        padding=4,
        fontsize=10
    )

    ax.set_title("(a) Total API Calls")
    ax.set_ylabel("API Calls")
    ax.set_xlabel("Canary Stage")
    ax.set_xticks(x, stages)
    ax.set_ylim(0, 150)
    ax.grid(axis="y")

    # --------------------------------------------------------
    # (b) Total Token Consumption
    # --------------------------------------------------------

    ax = axes[0, 1]

    # Plot input tokens.
    ax.bar(
        x,
        input_tokens,
        width=0.55,
        color=COLOR_V1,
        label="Input"
    )

    # Stack output tokens above input tokens.
    ax.bar(
        x,
        output_tokens,
        bottom=input_tokens,
        width=0.55,
        color=COLOR_V2,
        label="Output"
    )

    # Calculate the starting position of thinking tokens.
    token_bottom = [
        input_count + output_count
        for input_count, output_count in zip(
            input_tokens,
            output_tokens
        )
    ]

    # Stack thinking tokens above input and output tokens.
    bars_thinking = ax.bar(
        x,
        thinking_tokens,
        bottom=token_bottom,
        width=0.55,
        color=COLOR_SUCCESS,
        label="Thinking"
    )

    # Display the total token count above each stacked bar.
    ax.bar_label(
        bars_thinking,
        labels=[
            f"{tokens:,}"
            for tokens in total_tokens
        ],
        padding=4,
        fontsize=9
    )

    ax.set_title("(b) Total Token Consumption")
    ax.set_ylabel("Tokens")
    ax.set_xlabel("Canary Stage")
    ax.set_xticks(x, stages)
    ax.set_ylim(0, 240000)
    ax.grid(axis="y")

    # Format the token axis using thousands.
    ax.set_yticks(
        [0, 50000, 100000, 150000, 200000],
        ["0", "50k", "100k", "150k", "200k"]
    )

    # Place the legend inside the unused upper-left area.
    ax.legend(
        loc="upper left",
        frameon=False,
        fontsize=9
    )

    # --------------------------------------------------------
    # (c) API Calls per Completion
    # --------------------------------------------------------

    ax = axes[1, 0]

    ax.plot(
        x,
        calls_per_request,
        color=COLOR_V2,
        marker="o",
        linewidth=1.8,
        markersize=6
    )

    # Display the normalized API call count.
    for i, value in enumerate(calls_per_request):
        ax.annotate(
            f"{value:.2f}",
            xy=(i, value),
            xytext=(0, 8),
            textcoords="offset points",
            ha="center",
            fontsize=9
        )

    ax.set_title("(c) API Calls per Completion")
    ax.set_ylabel("API Calls / Completion")
    ax.set_xlabel("Canary Stage")
    ax.set_xticks(x, stages)
    ax.set_ylim(0, 6)
    ax.set_xlim(-0.3, 3.3)
    ax.grid(axis="y")

    # --------------------------------------------------------
    # (d) Tokens per Completion
    # --------------------------------------------------------

    ax = axes[1, 1]

    ax.plot(
        x,
        tokens_per_request,
        color=COLOR_V2,
        marker="o",
        linewidth=1.8,
        markersize=6
    )

    # Display the normalized token consumption.
    for i, value in enumerate(tokens_per_request):
        ax.annotate(
            f"{value:,.0f}",
            xy=(i, value),
            xytext=(0, 8),
            textcoords="offset points",
            ha="center",
            fontsize=9
        )

    ax.set_title("(d) Tokens per Completion")
    ax.set_ylabel("Tokens / Completion")
    ax.set_xlabel("Canary Stage")
    ax.set_xticks(x, stages)
    ax.set_ylim(0, 9000)
    ax.set_xlim(-0.3, 3.3)
    ax.grid(axis="y")

    # Format the normalized token axis using thousands.
    ax.set_yticks(
        [0, 2000, 4000, 6000, 8000],
        ["0", "2k", "4k", "6k", "8k"]
    )

    # Adjust the spacing between the four subplots.
    fig.tight_layout(pad=2.0)

    # Save the figure in both PNG and PDF formats.
    save_figure(fig, "llm_resource_consumption")


# ============================================================
# Figure 10: Cost Comparison
# ============================================================

def plot_cost_comparison():
    """Compare the estimated operational costs of Checkout v1 and v2."""

    # Define the two baseline service implementations.
    versions = ["Checkout v1", "Checkout v2"]
    x = list(range(len(versions)))

    # Store the estimated infrastructure and model costs in CAD.
    # Source: baseline cost analysis results.
    infrastructure_costs = [0.012847, 0.012847]
    model_costs = [0.000000, 0.283728]

    # Calculate the estimated total operational costs.
    total_costs = [
        infrastructure + model
        for infrastructure, model in zip(
            infrastructure_costs,
            model_costs
        )
    ]

    # Store the client-side checkout request counts.
    request_counts = [26, 15]

    # Calculate the estimated cost per checkout request.
    costs_per_request = [
        cost / requests
        for cost, requests in zip(
            total_costs,
            request_counts
        )
    ]

    # Define the adopted cost acceptance threshold in CAD.
    cost_threshold = 0.05

    # Create two horizontal subplots.
    fig, axes = plt.subplots(
        1, 2,
        figsize=(10, 4.2)
    )

    # --------------------------------------------------------
    # (a) Estimated Total Cost
    # --------------------------------------------------------

    ax = axes[0]

    # Plot the allocated shared infrastructure costs.
    ax.bar(
        x,
        infrastructure_costs,
        width=0.5,
        color=COLOR_V1,
        label="Infrastructure"
    )

    # Stack the estimated model costs above infrastructure costs.
    bars_model = ax.bar(
        x,
        model_costs,
        bottom=infrastructure_costs,
        width=0.5,
        color=COLOR_V2,
        label="Model Usage"
    )

    # Display the estimated total cost above each stacked bar.
    ax.bar_label(
        bars_model,
        labels=[
            f"{cost:.6f}"
            for cost in total_costs
        ],
        label_type="edge",
        padding=5,
        fontsize=10
    )

    # Calculate the model cost share of Checkout v2.
    model_cost_share = (
        model_costs[1] / total_costs[1] * 100
    )

    # Display the model cost share inside the v2 bar.
    ax.text(
        x[1],
        infrastructure_costs[1] + model_costs[1] / 2,
        f"{model_cost_share:.2f}%",
        ha="center",
        va="center",
        color="black",
        fontsize=10
    )

    # Configure the total cost subplot.
    ax.set_title(
        "(a) Estimated Total Cost",
        y=1.20,
        pad=0
    )

    ax.set_ylabel("Estimated Cost (CAD)")
    ax.set_xticks(x, versions)
    ax.set_ylim(0, 0.35)
    ax.set_xlim(-0.6, 1.6)
    ax.grid(axis="y")

    # Place the legend between the title and plotting area.
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=2,
        frameon=False,
        fontsize=9
    )

    # --------------------------------------------------------
    # (b) Estimated Cost per Request
    # --------------------------------------------------------

    ax = axes[1]

    # Plot the estimated cost per checkout request.
    bars = ax.bar(
        x,
        costs_per_request,
        width=0.5,
        color=[COLOR_V1, COLOR_V2]
    )

    # Display the estimated cost per request above each bar.
    ax.bar_label(
        bars,
        labels=[
            f"{cost:.6f}"
            for cost in costs_per_request
        ],
        padding=5,
        fontsize=10
    )

    # Display the cost acceptance threshold.
    ax.axhline(
        y=cost_threshold,
        color=COLOR_THRESHOLD,
        linestyle="--",
        linewidth=1.2
    )

    # Display the threshold label above the dashed line.
    ax.text(
        0.98,
        0.052,
        "Threshold: CAD 0.05",
        transform=ax.get_yaxis_transform(),
        ha="right",
        fontsize=9,
        color=COLOR_THRESHOLD
    )

    # Include the client-side request counts in the tick labels.
    version_labels = [
        f"{version}\n(n = {count})"
        for version, count in zip(
            versions,
            request_counts
        )
    ]

    # Configure the cost per request subplot.
    ax.set_title(
        "(b) Estimated Cost per Request",
        y=1.20,
        pad=0
    )

    ax.set_ylabel("Cost per Request (CAD)")
    ax.set_xticks(x, version_labels)
    ax.set_ylim(0, 0.06)
    ax.set_xlim(-0.6, 1.6)
    ax.grid(axis="y")

    # Reserve sufficient space for titles and legends.
    fig.subplots_adjust(
        left=0.09,
        right=0.98,
        bottom=0.18,
        top=0.75,
        wspace=0.35
    )

    # Save the figure in both PNG and PDF formats.
    save_figure(fig, "cost_comparison")


# Execute the plotting functions when the script is run directly.
if __name__ == "__main__":
    plot_baseline_performance()
    plot_canary_traffic_distribution()
    plot_canary_operational_performance()
    plot_application_level_evaluation()
    plot_llm_resource_consumption()
    plot_cost_comparison()