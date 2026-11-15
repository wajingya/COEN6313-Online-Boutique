
"""Unit tests for the non-sensitive expected order snapshot."""

from checkout import build_expected_order_snapshot


def test_expected_order_snapshot_structure():
    """Verify that the snapshot contains the expected order data."""

    # Prepare validated checkout state with two products.
    state = {
        "items": [
            {
                "product_id": "product-001",
                "quantity": 2,
                "cost": {
                    "currency_code": "CAD",
                    "units": 19,
                    "nanos": 990000000,
                },
            },
            {
                "product_id": "product-002",
                "quantity": 1,
                "cost": {
                    "currency_code": "CAD",
                    "units": 10,
                    "nanos": 0,
                },
            },
        ],
        "shipping_cost": {
            "currency_code": "CAD",
            "units": 5,
            "nanos": 0,
        },
    }

    # Build the expected order snapshot.
    snapshot = build_expected_order_snapshot(state, "CAD")

    # Verify the snapshot's top-level fields.
    assert set(snapshot) == {"currency", "items", "shipping_cost"}
    assert snapshot["currency"] == "CAD"

    # Verify that product details match the validated state.
    assert snapshot["items"] == state["items"]
    assert snapshot["shipping_cost"] == state["shipping_cost"]


def test_expected_order_snapshot_excludes_sensitive_data():
    """Verify that personal and payment data are excluded."""

    # Include sensitive fields in the source state.
    state = {
        "items": [
            {
                "product_id": "product-001",
                "quantity": 1,
                "cost": {
                    "currency_code": "CAD",
                    "units": 20,
                    "nanos": 0,
                },
            }
        ],
        "shipping_cost": {
            "currency_code": "CAD",
            "units": 5,
            "nanos": 0,
        },
        "email": "customer@example.com",
        "credit_card_number": "4111111111111111",
        "credit_card_cvv": "123",
        "address": {
            "street_address": "123 Example Street",
            "city": "Montreal",
        },
        "transaction_id": "transaction-secret",
    }

    # Build the expected order snapshot.
    snapshot = build_expected_order_snapshot(state, "CAD")

    # Check that the snapshot contains only the approved fields.
    assert set(snapshot) == {"currency", "items", "shipping_cost"}

    # Check that sensitive values are not included anywhere in the snapshot.
    snapshot_text = str(snapshot)

    assert "customer@example.com" not in snapshot_text
    assert "4111111111111111" not in snapshot_text
    assert "123 Example Street" not in snapshot_text
    assert "transaction-secret" not in snapshot_text


def test_expected_order_snapshot_is_independent():
    """Verify that later state changes do not modify the snapshot."""

    state = {
        "items": [
            {
                "product_id": "product-001",
                "quantity": 1,
                "cost": {
                    "currency_code": "CAD",
                    "units": 20,
                    "nanos": 0,
                },
            }
        ],
        "shipping_cost": {
            "currency_code": "CAD",
            "units": 5,
            "nanos": 0,
        },
    }

    snapshot = build_expected_order_snapshot(state, "CAD")

    # Modify the original state after creating the snapshot.
    state["items"][0]["quantity"] = 99
    state["items"][0]["cost"]["units"] = 999
    state["shipping_cost"]["units"] = 999

    # Verify that the saved snapshot retains the original values.
    assert snapshot["items"][0]["quantity"] == 1
    assert snapshot["items"][0]["cost"]["units"] == 20
    assert snapshot["shipping_cost"]["units"] == 5
