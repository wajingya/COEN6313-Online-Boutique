
from types import SimpleNamespace
from unittest.mock import patch

from agent import dispatch_tool


def mock_charge_payment(**kwargs):
    return {
        "transaction_id": "mock-transaction-001",
        "success": True,
    }


def test_payment_guard():
    state = {
        "payment_attempted": False,
        "payment_confirmed": False,
        "transaction_id": None,
        "total_validated": True,
    }

    function_call = SimpleNamespace(
        name="charge_payment",
        args={
            "amount": {
                "currency_code": "CAD",
                "units": 38,
                "nanos": 780000000,
            },
            "credit_card": {
                "credit_card_number": "TEST_ONLY",
                "credit_card_cvv": 123,
                "credit_card_expiration_year": 2030,
                "credit_card_expiration_month": 12,
            },
        },
    )

    with patch.dict(
        "agent.TOOL_REGISTRY",
        {"charge_payment": mock_charge_payment},
    ):
        first_result = dispatch_tool(function_call, state)
        print("First payment:", first_result)

        try:
            dispatch_tool(function_call, state)
            raise AssertionError("Duplicate payment was not blocked")
        except RuntimeError as exc:
            if str(exc) == "Duplicate payment was not blocked":
                raise
            print("Second payment:", exc)

    assert state["payment_confirmed"] is True
    assert state["transaction_id"] == "mock-transaction-001"


def test_unvalidated_payment():
    state = {
        "payment_attempted": False,
        "payment_confirmed": False,
        "transaction_id": None,
        "total_validated": False,
    }

    function_call = SimpleNamespace(
        name="charge_payment",
        args={
            "amount": {
                "currency_code": "CAD",
                "units": 38,
                "nanos": 780000000,
            },
            "credit_card": {},
        },
    )

    with patch.dict(
        "agent.TOOL_REGISTRY",
        {"charge_payment": mock_charge_payment},
    ):
        try:
            dispatch_tool(function_call, state)
            raise AssertionError("Unvalidated payment was allowed")
        except RuntimeError as exc:
            if str(exc) == "Unvalidated payment was allowed":
                raise
            print("Payment Guard:", exc)

    assert state["payment_attempted"] is False


if __name__ == "__main__":
    test_payment_guard()
    test_unvalidated_payment()
