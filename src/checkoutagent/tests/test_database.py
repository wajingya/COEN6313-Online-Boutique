
import os
import uuid

import pytest
from pymongo import MongoClient

from database import (
    create_execution,
    get_execution,
    update_execution,
    DATABASE_NAME,
    COLLECTION_NAME,
    CHECKPOINT_NAMES,
)


@pytest.fixture
def execution_record():
    """
    Create a temporary MongoDB execution record
    and delete it after the test.
    """
    if not os.environ.get("MONGODB_URI"):
        pytest.skip("MONGODB_URI is not configured")

    user_id = f"test_user_{uuid.uuid4()}"
    execution_id = create_execution(user_id)

    try:
        yield execution_id
    finally:
        client = MongoClient(os.environ["MONGODB_URI"])
        try:
            client[DATABASE_NAME][COLLECTION_NAME].delete_one(
                {"execution_id": execution_id}
            )
        finally:
            client.close()


@pytest.mark.integration
def test_create_execution(execution_record):
    """Verify initial execution status and checkpoints."""
    record = get_execution(execution_record)

    assert record is not None
    assert record["execution_id"] == execution_record
    assert record["status"] == "STARTED"
    assert len(record["checkpoints"]) == 11
    assert set(record["checkpoints"]) == set(CHECKPOINT_NAMES)
    assert all(value is False for value in record["checkpoints"].values())


@pytest.mark.integration
def test_get_execution(execution_record):
    """Verify that an execution record can be retrieved."""
    record = get_execution(execution_record)

    assert record is not None
    assert record["user_id"].startswith("test_user_")
    assert record["invariants"] == {}
    assert record["du_coverage"] == []
    assert record["error"] is None


@pytest.mark.integration
def test_update_checkpoints(execution_record):
    """Verify checkpoint persistence."""
    record = get_execution(execution_record)
    checkpoints = record["checkpoints"]

    checkpoints["CART_RETRIEVED"] = True
    checkpoints["PRODUCTS_RETRIEVED"] = True

    update_execution(
        execution_record,
        checkpoints=checkpoints,
    )

    updated = get_execution(execution_record)

    assert updated["checkpoints"]["CART_RETRIEVED"] is True
    assert updated["checkpoints"]["PRODUCTS_RETRIEVED"] is True
    assert updated["checkpoints"]["PAYMENT_CONFIRMED"] is False


@pytest.mark.integration
@pytest.mark.parametrize("status", ["COMPLETED", "FAILED"])
def test_update_status(execution_record, status):
    """Verify execution status updates."""
    update_execution(
        execution_record,
        status=status,
    )

    updated = get_execution(execution_record)

    assert updated["status"] == status
