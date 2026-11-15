
from copy import deepcopy

import pytest

from state import (
    create_execution_state,
    build_validated_order_state,
    validate_and_set_total,
)


@pytest.fixture
def valid_tool_state():
    """Prepare valid tool results for product currency validation."""

    usd_price = {
        "currency_code": "USD",
        "units": 10,
        "nanos": 0,
    }

    cad_price = {
        "currency_code": "CAD",
        "units": 14,
        "nanos": 0,
    }

    usd_shipping = {
        "currency_code": "USD",
        "units": 5,
        "nanos": 0,
    }

    cad_shipping = {
        "currency_code": "CAD",
        "units": 7,
        "nanos": 0,
    }

    state = create_execution_state()
    state.update({
        "user_id": "test-user-001",
        "currency": "CAD",
        "tool_results": [
            {
                "tool": "get_cart",
                "arguments": {"user_id": "test-user-001"},
                "result": {
                    "user_id": "test-user-001",
                    "items": [
                        {"product_id": "product-001", "quantity": 2}
                    ],
                },
            },
            {
                "tool": "get_product",
                "arguments": {"product_id": "product-001"},
                "result": {
                    "product_id": "product-001",
                    "price_usd": deepcopy(usd_price),
                },
            },
            {
                "tool": "convert_currency",
                "arguments": {
                    **usd_price,
                    "to_code": "CAD",
                },
                "result": deepcopy(cad_price),
            },
            {
                "tool": "get_shipping_quote",
                "arguments": {},
                "result": deepcopy(usd_shipping),
            },
            {
                "tool": "convert_currency",
                "arguments": {
                    **usd_shipping,
                    "to_code": "CAD",
                },
                "result": deepcopy(cad_shipping),
            },
        ],
    })

    return state


def test_inv04_valid_currency(valid_tool_state):
    """INV04-T01: Valid product conversion records True."""

    state = build_validated_order_state(valid_tool_state)

    assert state["invariants"]["INV-04"] is True
    assert state["checkpoints"]["PRODUCT_PRICES_CONVERTED"] is True


def test_inv04_missing_conversion(valid_tool_state):
    """INV04-T02: Missing product conversion records False."""

    state = valid_tool_state

    state["tool_results"] = [
        record
        for record in state["tool_results"]
        if not (
            record["tool"] == "convert_currency"
            and record["arguments"]["units"] == 10
        )
    ]

    with pytest.raises(ValueError, match="Missing price conversion"):
        build_validated_order_state(state)

    assert state["invariants"]["INV-04"] is False
    assert state["checkpoints"]["PRODUCT_PRICES_CONVERTED"] is False


def test_inv05_valid_total():
    """INV05-T01: Successful Python total calculation records True."""

    state = create_execution_state()
    state["items"] = [
        {
            "product_id": "product-001",
            "quantity": 2,
            "cost": {
                "currency_code": "CAD",
                "units": 14,
                "nanos": 0,
            },
        }
    ]
    state["shipping_cost"] = {
        "currency_code": "CAD",
        "units": 7,
        "nanos": 0,
    }

    total = validate_and_set_total(state)

    assert total == {
        "currency_code": "CAD",
        "units": 35,
        "nanos": 0,
    }
    assert state["invariants"]["INV-05"] is True
    assert state["checkpoints"]["TOTAL_CALCULATED"] is True


def test_inv05_currency_mismatch():
    """INV05-T02: Currency mismatch records False."""

    state = create_execution_state()
    state["items"] = [
        {
            "product_id": "product-001",
            "quantity": 1,
            "cost": {
                "currency_code": "USD",
                "units": 10,
                "nanos": 0,
            },
        }
    ]
    state["shipping_cost"] = {
        "currency_code": "CAD",
        "units": 7,
        "nanos": 0,
    }

    with pytest.raises(ValueError, match="Currency mismatch"):
        validate_and_set_total(state)

    assert state["invariants"]["INV-05"] is False
    assert state["total_validated"] is False
    assert state["checkpoints"]["TOTAL_CALCULATED"] is False
