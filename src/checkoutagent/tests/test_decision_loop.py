
from agent import run_decision_loop
from state import build_validated_order_state

import pytest

@pytest.mark.integration
def test_decision_loop():
    result = run_decision_loop(
        user_id="demo-user-001",
        currency="CAD",
        address={
            "street_address": "1600 Amphitheatre Parkway",
            "city": "Mountain View",
            "state": "CA",
            "country": "United States",
            "zip_code": 94043,
        },
        max_iterations=10,
    )

    state = result["execution_state"]

    state = build_validated_order_state(state)

    print("Validated Items:", state["items"])
    print("Validated Shipping:", state["shipping_cost"])
    print("Validated Total:", state["total"])

    print("Final Agent Response:", result["agent_response"])
    print("Executed Tools:", [
        entry["tool"] for entry in state["tool_results"]
    ])


if __name__ == "__main__":
    test_decision_loop()
