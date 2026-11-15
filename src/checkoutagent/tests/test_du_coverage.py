
from state import create_execution_state, record_du
from test_checkout_persistence import checkout_mocks
from checkout import execute_checkout
import pytest



def test_du_coverage_initialization():
    """Verify that each execution starts with empty DU coverage."""
    state = create_execution_state()

    assert state["du_coverage"] == []


def test_record_du():
    """Verify that a covered DU-pair is recorded."""
    state = create_execution_state()

    record_du(state, "DU-01")

    assert state["du_coverage"] == ["DU-01"]


def test_record_du_no_duplicates():
    """Verify that repeated DU-pairs are recorded only once."""
    state = create_execution_state()

    record_du(state, "DU-01")
    record_du(state, "DU-02")
    record_du(state, "DU-01")

    assert state["du_coverage"] == ["DU-01", "DU-02"]


def test_du_coverage_isolation():
    """Verify that different executions have independent DU coverage."""
    first_state = create_execution_state()
    second_state = create_execution_state()

    record_du(first_state, "DU-01")

    assert first_state["du_coverage"] == ["DU-01"]
    assert second_state["du_coverage"] == []


def test_successful_checkout_du_coverage(checkout_mocks):
    """Verify that successful checkout persists all seven DU-pairs."""
    mocks = checkout_mocks

    execute_checkout(mocks["request"])

    expected_coverage = {
        f"DU-{i:02d}" for i in range(1, 8)
    }

    # Verify coverage recorded in the execution state.
    assert set(mocks["state"]["du_coverage"]) == expected_coverage

    # Verify coverage passed to the MongoDB update function.
    completed_updates = [
        call.kwargs
        for call in mocks["update"].call_args_list
        if call.kwargs.get("status") == "COMPLETED"
    ]

    assert len(completed_updates) == 1
    assert set(completed_updates[0]["du_coverage"]) == expected_coverage


def test_gemini_failure_du_coverage(checkout_mocks):
    """Verify that Gemini failure preserves only early DU coverage."""
    mocks = checkout_mocks
    mocks["agent"].side_effect = RuntimeError("Gemini failure")

    with pytest.raises(RuntimeError, match="Gemini failure"):
        execute_checkout(mocks["request"])

    failure_update = mocks["update"].call_args.kwargs

    assert failure_update["status"] == "FAILED"
    assert set(failure_update["du_coverage"]) == {
        "DU-01",
        "DU-02",
    }


def test_payment_failure_du_coverage(checkout_mocks):
    """Verify that payment failure preserves coverage before payment completion."""
    mocks = checkout_mocks
    mocks["payment"].side_effect = RuntimeError("Payment failure")

    with pytest.raises(RuntimeError, match="Payment failure"):
        execute_checkout(mocks["request"])

    failure_update = mocks["update"].call_args.kwargs

    expected_coverage = {
        f"DU-{i:02d}" for i in range(1, 6)
    }

    assert failure_update["status"] == "FAILED"
    assert set(failure_update["du_coverage"]) == expected_coverage

    # Later workflow stages must not execute.
    mocks["shipping"].assert_not_called()


def test_shipping_failure_du_coverage(checkout_mocks):
    """Verify that shipping failure preserves coverage through payment."""
    mocks = checkout_mocks
    mocks["shipping"].side_effect = RuntimeError("Shipping failure")

    with pytest.raises(RuntimeError, match="Shipping failure"):
        execute_checkout(mocks["request"])

    failure_update = mocks["update"].call_args.kwargs

    expected_coverage = {
        f"DU-{i:02d}" for i in range(1, 7)
    }

    assert failure_update["status"] == "FAILED"
    assert set(failure_update["du_coverage"]) == expected_coverage

    # Payment completed, but shipping did not return a result.
    mocks["payment"].assert_called_once()
    mocks["shipping"].assert_called_once()


def test_missing_tracking_id_du_coverage(checkout_mocks):
    """Verify full DU coverage when tracking ID validation fails."""
    mocks = checkout_mocks
    mocks["shipping"].return_value = {
        "tracking_id": "",
        "success": True,
    }

    with pytest.raises(ValueError, match="Missing tracking ID"):
        execute_checkout(mocks["request"])

    failure_update = mocks["update"].call_args.kwargs

    expected_coverage = {
        f"DU-{i:02d}" for i in range(1, 8)
    }

    assert failure_update["status"] == "FAILED"
    assert set(failure_update["du_coverage"]) == expected_coverage

    # The required workflow failed, so post-checkout actions must not run.
    mocks["cart"].assert_not_called()
    mocks["email"].assert_not_called()