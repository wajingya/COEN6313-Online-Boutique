
"""Export aggregated checkout evaluation metrics to Cloud Monitoring."""

import os
import threading
import time

from google.cloud import monitoring_v3


METRIC_PREFIX = "custom.googleapis.com/checkoutagent"
EXPORT_INTERVAL = 60

_lock = threading.Lock()
_last_export = time.monotonic()
_pending = {
    "total": 0,
    "correct": 0,
    "consistent": 0,
    "du_coverage_sum": 0.0,
}


def export_evaluation_metrics(evaluation):
    """Accumulate evaluations and periodically export aggregated metrics."""

    global _last_export

    with _lock:
        _pending["total"] += 1
        _pending["correct"] += evaluation["correctness"] is True
        _pending["consistent"] += evaluation["data_consistency"] is True
        _pending["du_coverage_sum"] += evaluation["du_coverage"]

        if time.monotonic() - _last_export < EXPORT_INTERVAL:
            return

        # Snapshot the current aggregation window.
        snapshot = _pending.copy()
        _pending.update({
            "total": 0,
            "correct": 0,
            "consistent": 0,
            "du_coverage_sum": 0.0,
        })
        _last_export = time.monotonic()

    # Send metrics outside the lock.
    _write_metrics(snapshot)


def _write_metrics(snapshot):
    """Write aggregated metrics to Google Cloud Monitoring."""

    project_id = os.environ["GOOGLE_CLOUD_PROJECT"]
    client = monitoring_v3.MetricServiceClient()

    total = snapshot["total"]

    if total == 0:
        return

    values = {
        "checkout_correctness": snapshot["correct"] / total * 100,
        "checkout_data_consistency": snapshot["consistent"] / total * 100,
        "checkout_du_coverage": snapshot["du_coverage_sum"] / total,
    }

    now = time.time()
    seconds = int(now)
    nanos = int((now - seconds) * 1_000_000_000)

    time_series = []

    for metric_name, value in values.items():
        series = monitoring_v3.TimeSeries()
        series.metric.type = f"{METRIC_PREFIX}/{metric_name}"
        series.metric.labels["version"] = "v2"

        series.resource.type = "global"
        series.resource.labels["project_id"] = project_id

        point = monitoring_v3.Point({
            "interval": {
                "end_time": {
                    "seconds": seconds,
                    "nanos": nanos,
                }
            },
            "value": {
                "double_value": float(value),
            },
        })

        series.points = [point]
        time_series.append(series)

    client.create_time_series(
        name=f"projects/{project_id}",
        time_series=time_series,
        timeout=10,
    )
