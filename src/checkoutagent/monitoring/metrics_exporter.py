
"""Export aggregated checkout evaluation metrics to Cloud Monitoring."""

import os
import threading
import time

from google.cloud import monitoring_v3


METRIC_PREFIX = "custom.googleapis.com/checkoutagent"
EXPORT_INTERVAL = 60

_lock = threading.Lock()
# _last_export = time.monotonic()
_export_thread = None
_pending = {
    "total": 0,
    "correct": 0,
    "consistent": 0,
    "du_coverage_sum": 0.0,
}


# def export_evaluation_metrics(evaluation):
#     """Accumulate evaluations and periodically export aggregated metrics."""

#     global _last_export

#     with _lock:
#         _pending["total"] += 1
#         _pending["correct"] += evaluation["correctness"] is True
#         _pending["consistent"] += evaluation["data_consistency"] is True
#         _pending["du_coverage_sum"] += evaluation["du_coverage"]

#         if time.monotonic() - _last_export < EXPORT_INTERVAL:
#             return

#         # Snapshot the current aggregation window.
#         snapshot = _pending.copy()
#         _pending.update({
#             "total": 0,
#             "correct": 0,
#             "consistent": 0,
#             "du_coverage_sum": 0.0,
#         })
#         # _last_export = time.monotonic()
#         _export_thread = None

#     # Send metrics outside the lock.
#     _write_metrics(snapshot)
def export_evaluation_metrics(evaluation):
    """Accumulate checkout evaluation metrics."""

    global _export_thread

    with _lock:
        _pending["total"] += 1
        _pending["correct"] += evaluation["correctness"] is True
        _pending["consistent"] += evaluation["data_consistency"] is True
        _pending["du_coverage_sum"] += evaluation["du_coverage"]

        # Start the background exporter only once per process.
        if _export_thread is None:
            _export_thread = threading.Thread(
                target=_periodic_export,
                daemon=True,
            )
            _export_thread.start()


def _periodic_export():
    """Export pending metrics at fixed time intervals."""

    while True:
        time.sleep(EXPORT_INTERVAL)
        _flush_metrics()


def _flush_metrics():
    """Export accumulated metrics and restore them if export fails."""

    with _lock:
        if _pending["total"] == 0:
            return

        # Snapshot the current aggregation window.
        snapshot = _pending.copy()

        _pending.update({
            "total": 0,
            "correct": 0,
            "consistent": 0,
            "du_coverage_sum": 0.0,
        })

    try:
        # Send metrics outside the lock.
        _write_metrics(snapshot)

    except Exception as exc:
        # Restore pending metrics if the export fails.
        with _lock:
            for key, value in snapshot.items():
                _pending[key] += value

        print(f"[Monitoring] Metric export failed: {exc}", flush=True)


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

        # series.resource.type = "global"
        # series.resource.labels["project_id"] = project_id
        # Identify the Kubernetes container producing the metrics.
        series.resource.type = "k8s_container"
        series.resource.labels["project_id"] = project_id
        series.resource.labels["location"] = "us-central1"
        series.resource.labels["cluster_name"] = "online-boutique-cluster"
        series.resource.labels["namespace_name"] = "default"
        series.resource.labels["pod_name"] = os.environ["HOSTNAME"]
        series.resource.labels["container_name"] = "checkoutagent-v2"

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
