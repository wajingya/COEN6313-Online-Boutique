
from state import create_execution_state, validate_and_set_total


def test_execution_state():
    state = create_execution_state()

    assert state["status"] == "STARTED"
    assert state["total_validated"] is False

    # Simulated validated tool results
    state["items"] = [
        {
            "quantity": 1,
            "cost": {
                "currency_code": "CAD",
                "units": 26,
                "nanos": 749997346,
            },
        }
    ]

    state["shipping_cost"] = {
        "currency_code": "CAD",
        "units": 12,
        "nanos": 30138876,
    }

    total = validate_and_set_total(state)

    print("Calculated Total:", total)
    print("Total Validated:", state["total_validated"])
    print(
        "Checkpoint:",
        state["checkpoints"]["TOTAL_CALCULATED"],
    )

    assert total == {
        "currency_code": "CAD",
        "units": 38,
        "nanos": 780136222,
    }
    assert state["total_validated"] is True
    assert state["checkpoints"]["TOTAL_CALCULATED"] is True


if __name__ == "__main__":
    test_execution_state()
