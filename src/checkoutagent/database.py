
import os
import uuid
from datetime import datetime, timezone

from pymongo import MongoClient

from pathlib import Path
from dotenv import load_dotenv


DATABASE_NAME = "checkout_agent"
COLLECTION_NAME = "executions"

CHECKPOINT_NAMES = [
    "CART_RETRIEVED",
    "PRODUCTS_RETRIEVED",
    "PRODUCT_PRICES_CONVERTED",
    "SHIPPING_QUOTED",
    "SHIPPING_COST_CONVERTED",
    "TOTAL_CALCULATED",
    "PAYMENT_CONFIRMED",
    "SHIPMENT_CONFIRMED",
    "ORDER_RESULT_VALID",
    "CART_CLEARED",
    "EMAIL_SENT",
]

def get_collection():
    """Connect to MongoDB and return the executions collection."""
    # Load the local .env file without overriding existing environment variables.
    env_path = Path(__file__).resolve().parent / ".env"
    # If MONGODB_URI already exists, it will not be overridden.
    load_dotenv(env_path, override=False)

    # Read the MongoDB connection URI from the environment variable.
    uri = os.environ["MONGODB_URI"]
    # Build the MongoDB Client
    client = MongoClient(
        uri,
        serverSelectionTimeoutMS=5000,
    )
    # Select the Database and Collection
    return client[DATABASE_NAME][COLLECTION_NAME]


def create_execution(user_id: str) -> str:
    """Create a new execution record and return its execution ID."""
    # Generate the Execution ID and timestamp
    execution_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    # Create the document for the current execution 
    document = {
        "execution_id": execution_id,
        "user_id": user_id,
        "status": "STARTED",
        "checkpoints": {
            name: False for name in CHECKPOINT_NAMES
        },
        "invariants": {},
        "du_coverage": [],
        "expected_order": None,  # Store the validated, non-sensitive expected order snapshot.
        "created_at": now,
        "updated_at": now,
        "error": None,
    }
    # Get the collection object for checkout_agent.executions.
    collection = get_collection()
    # Insert one document into MongoDB.
    collection.insert_one(document)

    return execution_id


def update_execution(execution_id: str, **fields) -> None:
    """Update selected fields of an existing execution record."""

    # **fields collects all additional keyword arguments into a dictionary.
    # This allows the function to update different fields using a single interface.
    # This is used to make this function as a general function for every update actions and fields

    # If there is no updating fields, termiate the update.
    if not fields:
        return

    # All allowed fields
    allowed_fields = {
        "status",
        "checkpoints",
        "invariants",
        "du_coverage",
        "expected_order",
        "error",
    }

    # Ensure that no unsupported fields are provided.
    unknown_fields = set(fields) - allowed_fields
    if unknown_fields:
        raise ValueError(
            f"Unsupported execution fields: {unknown_fields}"
        )

    # Update the timestamp
    fields["updated_at"] = datetime.now(timezone.utc)

    # Execute the MongoDB update
    collection = get_collection()

    result = collection.update_one(
        {"execution_id": execution_id},
        {"$set": fields},
    )

    # Check whether a matching record exists in the database.
    if result.matched_count != 1:
        raise ValueError(
            f"Execution not found: {execution_id}"
        )


def get_execution(execution_id: str) -> dict | None:
    """Retrieve an execution record by its execution ID."""
    collection = get_collection()
    # Find the matching record in the database.
    return collection.find_one(
        {"execution_id": execution_id},
        {"_id": 0},
    )



def list_executions(limit: int = 100) -> list[dict]:
    """Retrieve recent checkout execution records from MongoDB."""

    # Check whether the requested number of records is valid.
    if type(limit) is not int or limit <= 0:
        raise ValueError("limit must be a positive integer")

    # Get the existing MongoDB executions collection.
    collection = get_collection()

    # Specify the fields required for checkout evaluation.
    fields = {
        "_id": 0,
        "execution_id": 1,
        "status": 1,
        "checkpoints": 1,
        "invariants": 1,
        "du_coverage": 1,
        "expected_order": 1,  # Retrieve the expected order snapshot for C4 validation.
    }

    # Retrieve execution documents from MongoDB.
    # An empty filter means no status-based filtering.
    cursor = collection.find({}, fields)

    # Sort documents by creation time, newest first.
    cursor = cursor.sort("created_at", -1)

    # Retrieve at most the requested number of documents.
    cursor = cursor.limit(limit)

    # Convert the MongoDB cursor into a Python list.
    records = list(cursor)

    # Return the records for correctness and consistency evaluation.
    return records

