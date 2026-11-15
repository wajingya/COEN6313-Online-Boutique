
from copy import deepcopy
from unittest.mock import patch

import pytest

from checkout import execute_checkout, REQUIRED_CHECKPOINTS
from genproto import demo_pb2
from state import create_execution_state


@pytest.fixture
def checkout_mocks():
    """Prepare a validated checkout state and mock external services."""

    request = demo_pb2.PlaceOrderRequest(
        user_id="test-user-001",
        user_currency="CAD",
        email="test@example.com",
        address=demo_pb2.Address(
            street_address="1600 Amphitheatre Parkway",
            city="Mountain View",
            state="CA",
            country="United States",
            zip_code=94043,
        ),
    )

    address = {
        "street_address": request.address.street_address,
        "city": request.address.city,
        "state": request.address.state,
        "country": request.address.country,
        "zip_code": request.address.zip_code,
    }

    money = {
        "currency_code": "CAD",
        "units": 38,
        "nanos": 780000000,
    }

    state = create_execution_state()
    state.update({
        "address": deepcopy(address),
        "items": [{
            "product_id": "product-001",
            "quantity": 1,
            "cost": deepcopy(money),
        }],
        "shipping_cost": deepcopy(money),
        "total": deepcopy(money),
        "total_validated": True,
        "tool_results": [
            {
                "tool": "get_cart",
                "arguments": {"user_id": request.user_id},
                "result": {
                    "items": [
                        {"product_id": "product-001", "quantity": 1}
                    ]
                },
            },
            {
                "tool": "get_shipping_quote",
                "arguments": {
                    "address": address,
                    "items": [
                        {"product_id": "product-001", "quantity": 1}
                    ],
                },
                "result": deepcopy(money),
            },
        ],
    })

    for name in REQUIRED_CHECKPOINTS[:6]:
        state["checkpoints"][name] = True

    with (
        patch("checkout.create_execution") as mock_create,
        patch("checkout.update_execution") as mock_update,
        patch("checkout.run_decision_loop") as mock_agent,
        patch("checkout.build_validated_order_state") as mock_state,
        patch("checkout.charge_payment") as mock_payment,
        patch("checkout.ship_order") as mock_shipping,
        patch("checkout.empty_cart") as mock_cart,
        patch("checkout.send_confirmation") as mock_email,
    ):
        mock_create.return_value = "test-execution-001"
        mock_agent.return_value = {"execution_state": {}}
        mock_state.return_value = state


        # Capture checkpoint values at the exact time of each database update.
        checkpoint_snapshots = []

        def capture_update(execution_id, **fields):
            if "checkpoints" in fields:
                checkpoint_snapshots.append(deepcopy(fields["checkpoints"]))

        mock_update.side_effect = capture_update


        mock_payment.return_value = {
            "transaction_id": "MOCK-TXN-001",
            "success": True,
        }
        mock_shipping.return_value = {
            "tracking_id": "MOCK-TRACKING-001",
            "success": True,
        }

        yield {
            "request": request,
            "state": state,
            "snapshots": checkpoint_snapshots,
            "create": mock_create,
            "update": mock_update,
            "agent": mock_agent,
            "payment": mock_payment,
            "shipping": mock_shipping,
            "cart": mock_cart,
            "email": mock_email,
        }


def status_updates(mock_update):
    """Extract persisted execution status changes."""
    return [
        call.kwargs["status"]
        for call in mock_update.call_args_list
        if "status" in call.kwargs
    ]


def test_successful_checkout(checkout_mocks):
    """CP-01: Successful checkout must be marked COMPLETED."""
    mocks = checkout_mocks

    response = execute_checkout(mocks["request"])

    mocks["create"].assert_called_once_with("test-user-001")

    assert status_updates(mocks["update"]) == ["COMPLETED"]

    # Verify checkpoint persistence at each required stage.
    snapshots = mocks["snapshots"]

    assert len(snapshots) == 6

    assert sum(snapshots[0][name] for name in REQUIRED_CHECKPOINTS) == 6
    assert sum(snapshots[1][name] for name in REQUIRED_CHECKPOINTS) == 7
    assert sum(snapshots[2][name] for name in REQUIRED_CHECKPOINTS) == 8
    assert sum(snapshots[3][name] for name in REQUIRED_CHECKPOINTS) == 9

    assert snapshots[4]["CART_CLEARED"] is True
    assert snapshots[5]["EMAIL_SENT"] is True

    assert all(mocks["state"]["checkpoints"][name]
               for name in REQUIRED_CHECKPOINTS)
    assert response.order.shipping_tracking_id == "MOCK-TRACKING-001"

    mocks["cart"].assert_called_once()
    mocks["email"].assert_called_once()


def test_gemini_failure(checkout_mocks):
    """CP-02: Gemini failure must be persisted as FAILED."""
    mocks = checkout_mocks
    mocks["agent"].side_effect = RuntimeError("Gemini failure")

    with pytest.raises(RuntimeError, match="Gemini failure"):
        execute_checkout(mocks["request"])

    assert status_updates(mocks["update"]) == ["FAILED"]
    assert mocks["payment"].call_count == 0


def test_payment_failure(checkout_mocks):
    """CP-03: Payment failure must preserve earlier checkpoints."""
    mocks = checkout_mocks
    mocks["payment"].side_effect = RuntimeError("Payment failure")

    with pytest.raises(RuntimeError, match="Payment failure"):
        execute_checkout(mocks["request"])

    assert status_updates(mocks["update"]) == ["FAILED"]

    # Only the first six checkpoints should have been persisted.
    snapshots = mocks["snapshots"]

    assert len(snapshots) == 1
    assert sum(snapshots[0][name] for name in REQUIRED_CHECKPOINTS) == 6
    assert snapshots[0]["PAYMENT_CONFIRMED"] is False

    assert all(mocks["state"]["checkpoints"][name]
               for name in REQUIRED_CHECKPOINTS[:6])
    assert mocks["state"]["checkpoints"]["PAYMENT_CONFIRMED"] is False
    mocks["shipping"].assert_not_called()


def test_shipping_failure(checkout_mocks):
    """CP-04: Shipping failure must preserve payment confirmation."""
    mocks = checkout_mocks
    mocks["shipping"].side_effect = RuntimeError("Shipping failure")

    with pytest.raises(RuntimeError, match="Shipping failure"):
        execute_checkout(mocks["request"])

    assert status_updates(mocks["update"]) == ["FAILED"]

    # The first six checkpoints and payment confirmation must be persisted.
    snapshots = mocks["snapshots"]

    assert len(snapshots) == 2
    assert sum(snapshots[1][name] for name in REQUIRED_CHECKPOINTS) == 7
    assert snapshots[1]["PAYMENT_CONFIRMED"] is True
    assert snapshots[1]["SHIPMENT_CONFIRMED"] is False

    assert mocks["state"]["checkpoints"]["PAYMENT_CONFIRMED"] is True
    assert mocks["state"]["checkpoints"]["SHIPMENT_CONFIRMED"] is False


def test_nonblocking_failures(checkout_mocks):
    """CP-05: Cart and email failures must not fail checkout."""
    mocks = checkout_mocks
    mocks["cart"].side_effect = RuntimeError("Cart failure")
    mocks["email"].side_effect = RuntimeError("Email failure")

    response = execute_checkout(mocks["request"])

    assert response.order.order_id
    assert status_updates(mocks["update"]) == ["COMPLETED"]

    # Failed non-blocking operations must not persist successful checkpoints.
    snapshots = mocks["snapshots"]

    assert len(snapshots) == 4
    assert snapshots[-1]["CART_CLEARED"] is False
    assert snapshots[-1]["EMAIL_SENT"] is False

    assert mocks["state"]["checkpoints"]["CART_CLEARED"] is False
    assert mocks["state"]["checkpoints"]["EMAIL_SENT"] is False

    mocks["cart"].assert_called_once()
    mocks["email"].assert_called_once()


def test_failure_persistence_error(checkout_mocks):
    """CP-06: Database failure must not mask the original error."""
    mocks = checkout_mocks
    mocks["agent"].side_effect = RuntimeError("Original checkout failure")
    mocks["update"].side_effect = RuntimeError("MongoDB unavailable")

    with pytest.raises(RuntimeError, match="Original checkout failure"):
        execute_checkout(mocks["request"])

    assert status_updates(mocks["update"]) == ["FAILED"]
