
"""Integration tests for MongoDB execution record retrieval."""

import pytest

from database import list_executions

from evaluation.checkout_evaluator import (
    evaluate_execution,
    calculate_rates,
)


@pytest.mark.integration
def test_list_executions_from_mongodb():
    """Verify that execution records can be retrieved from MongoDB Atlas."""

    # Retrieve up to five existing execution documents.
    records = list_executions(limit=5)

    # Verify that MongoDB returns a Python list.
    assert isinstance(records, list)

    # Verify that the number of returned documents does not exceed the limit.
    assert len(records) <= 5

    # Verify the fields required for checkout evaluation.
    for record in records:
        assert "execution_id" in record
        assert "status" in record
        assert "checkpoints" in record
        assert "invariants" in record
        assert "du_coverage" in record


@pytest.mark.integration
def test_evaluate_mongodb_executions():
    """Verify evaluation of real MongoDB execution records."""

    # Retrieve up to 100 checkout execution documents from MongoDB.
    records = list_executions(limit=100)

    # Ensure the database contains execution records for this test.
    assert len(records) > 0, "No execution records found in MongoDB"

    # Evaluate the correctness, consistency, and DU coverage of each execution.
    results = []

    for record in records:
        result = evaluate_execution(record)
        results.append(result)

    # Calculate the evaluation rates across all retrieved executions.
    summary = calculate_rates(results)

    # Verify that every retrieved execution was included in the evaluation.
    assert summary["total"] == len(records)

    # Verify that all executions have incomplete correctness evaluation
    # because no corresponding gRPC responses were provided.
    for result in results:
        assert result["criteria"]["C4"] is None
        assert result["correctness"] is None

    # Verify that the data consistency rate is within the valid range.
    assert 0 <= summary["data_consistency_rate"] <= 100

    # Verify that each DU-pair coverage percentage is within the valid range.
    for result in results:
        assert 0 <= result["du_coverage"] <= 100
