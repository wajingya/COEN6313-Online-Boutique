
import pytest

from state import create_execution_state, record_invariant


def test_record_invariant_passed():
    """Verify that a passed invariant is recorded."""
    state = create_execution_state()

    record_invariant(state, "INV-01", True)

    assert state["invariants"] == {"INV-01": True}


def test_record_invariant_failed():
    """Verify that a failed invariant is recorded."""
    state = create_execution_state()

    record_invariant(state, "INV-02", False)

    assert state["invariants"] == {"INV-02": False}


def test_record_multiple_invariants():
    """Verify that multiple invariant results are preserved."""
    state = create_execution_state()

    record_invariant(state, "INV-01", True)
    record_invariant(state, "INV-02", False)

    assert state["invariants"] == {
        "INV-01": True,
        "INV-02": False,
    }


def test_record_invariant_invalid_type():
    """Reject non-boolean invariant results."""
    state = create_execution_state()

    with pytest.raises(TypeError, match="Invariant result must be a boolean"):
        record_invariant(state, "INV-01", "passed")
