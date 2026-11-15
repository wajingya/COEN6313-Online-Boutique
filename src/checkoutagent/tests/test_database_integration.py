# ============================================================
# MongoDB Atlas Integration Tests
# ============================================================

from pathlib import Path
from uuid import uuid4
import pytest

from dotenv import load_dotenv
from database import (
    get_collection,
    create_execution,
    update_execution,
    get_execution,
)


@pytest.fixture
def mongodb_collection():
    """Connect to the real MongoDB Atlas database."""
    env_path = Path(__file__).resolve().parents[1] / ".env"
    load_dotenv(env_path, override=True)

    return get_collection()


@pytest.mark.integration
def test_mongodb_connection(mongodb_collection):
    """DB-01: Verify the MongoDB Atlas connection."""

    result = mongodb_collection.database.client.admin.command("ping")

    assert result["ok"] == 1


@pytest.mark.integration
def test_mongodb_crud(mongodb_collection):
    """DB-02: Verify real execution state persistence."""

    user_id = f"integration-test-{uuid4()}"
    execution_id = None

    try:
        # CREATE: Insert a new execution document.
        execution_id = create_execution(user_id)

        document = get_execution(execution_id)

        assert document is not None
        assert document["user_id"] == user_id
        assert document["status"] == "STARTED"
        assert len(document["checkpoints"]) == 11
        assert all(value is False for value in document["checkpoints"].values())
        assert document["invariants"] == {}
        assert document["du_coverage"] == []

        # UPDATE: Persist checkpoints, invariants and DU coverage.
        checkpoints = document["checkpoints"].copy()
        checkpoints["CART_RETRIEVED"] = True

        update_execution(
            execution_id,
            status="COMPLETED",
            checkpoints=checkpoints,
            invariants={"INV-01": True},
            du_coverage=["DU-01", "DU-02"],
        )

        # READ: Retrieve the updated document from MongoDB.
        updated = get_execution(execution_id)

        assert updated["status"] == "COMPLETED"
        assert updated["checkpoints"]["CART_RETRIEVED"] is True
        assert updated["invariants"] == {"INV-01": True}
        assert updated["du_coverage"] == ["DU-01", "DU-02"]

    finally:
        # CLEANUP: Remove the test document from MongoDB Atlas.
        if execution_id is not None:
            mongodb_collection.delete_one({"execution_id": execution_id})