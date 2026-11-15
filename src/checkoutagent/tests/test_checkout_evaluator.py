
"""Unit tests for Checkout Agent v2 evaluation logic."""

import pytest

from evaluation.checkout_evaluator import (
    REQUIRED_CHECKPOINTS,
    REQUIRED_INVARIANTS,
    DU_PAIRS,
    evaluate_execution,
    calculate_rates,
)


@pytest.fixture
def valid_record():
    """Create an execution record with all required checks passed."""
    return {
        "execution_id": "exec-001",
        "status": "COMPLETED",
        "checkpoints": {
            name: True for name in REQUIRED_CHECKPOINTS
        },
        "invariants": {
            name: True for name in REQUIRED_INVARIANTS
        },
        "du_coverage": list(DU_PAIRS),
    }


def test_all_criteria_pass(valid_record):
    """TC01: All correctness and consistency criteria pass."""
    result = evaluate_execution(
        valid_record,
        response={"valid": True},
    )

    assert result["correctness"] is True
    assert result["data_consistency"] is True
    assert result["du_coverage"] == 100.0
    assert all(
        value is True
        for value in result["criteria"].values()
    )


def test_missing_grpc_response(valid_record):
    """TC02: Missing response prevents complete correctness evaluation."""
    result = evaluate_execution(valid_record)

    assert result["criteria"]["C4"] is None
    assert result["correctness"] is None
    assert result["data_consistency"] is True


def test_failed_required_checkpoint(valid_record):
    """TC03: A failed checkpoint violates correctness criterion C2."""
    valid_record["checkpoints"]["PAYMENT_CONFIRMED"] = False

    result = evaluate_execution(
        valid_record,
        response={"valid": True},
    )

    assert result["criteria"]["C2"] is False
    assert result["correctness"] is False


def test_failed_business_invariant(valid_record):
    """TC04: A failed invariant violates its consistency criterion."""
    valid_record["invariants"]["INV-05"] = False

    result = evaluate_execution(
        valid_record,
        response={"valid": True},
    )

    assert result["criteria"]["C3"] is False
    assert result["criteria"]["D4"] is False
    assert result["data_consistency"] is False
    assert result["correctness"] is False


def test_missing_invariant(valid_record):
    """TC05: An unevaluated invariant produces an unknown result."""
    del valid_record["invariants"]["INV-07"]

    result = evaluate_execution(
        valid_record,
        response={"valid": True},
    )

    assert result["criteria"]["C3"] is None
    assert result["criteria"]["D5"] is None
    assert result["data_consistency"] is None
    assert result["correctness"] is None


def test_du_coverage_deduplication(valid_record):
    """TC06: Only distinct, predefined DU-pairs count as covered."""
    valid_record["du_coverage"] = [
        "DU-01",
        "DU-02",
        "DU-02",
        "DU-04",
        "DU-99",
    ]

    result = evaluate_execution(valid_record)

    assert result["covered_du_pairs"] == [
        "DU-01",
        "DU-02",
        "DU-04",
    ]
    assert result["du_coverage"] == pytest.approx(3 / 7 * 100)


def test_calculate_evaluation_rates(valid_record):
    """TC07: Calculate rates across multiple checkout executions."""
    passed = evaluate_execution(
        valid_record,
        response={"valid": True},
    )

    failed_record = {
        **valid_record,
        "execution_id": "exec-002",
        "status": "FAILED",
        "invariants": {
            **valid_record["invariants"],
            "INV-03": False,
        },
    }

    failed = evaluate_execution(
        failed_record,
        response={"valid": False},
    )

    missing_response = evaluate_execution(valid_record)

    summary = calculate_rates([
        passed,
        failed,
        missing_response,
    ])

    assert summary["total"] == 3
    assert summary["correct"] == 1
    assert summary["consistent"] == 2
    assert summary["correctness_rate"] == pytest.approx(100 / 3)
    assert summary["data_consistency_rate"] == pytest.approx(200 / 3)


def test_empty_evaluation_results():
    """TC08: Empty input does not cause division by zero."""
    summary = calculate_rates([])

    assert summary["total"] == 0
    assert summary["correctness_rate"] is None
    assert summary["data_consistency_rate"] is None
