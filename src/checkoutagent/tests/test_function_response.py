
from agent import run_tool_round_trip

import pytest

@pytest.mark.integration
def test_function_response():
    response = run_tool_round_trip("demo-user-001")

    print("Gemini Response:", response.text)

    if response.function_calls:
        print("Additional Function Calls:", response.function_calls)


if __name__ == "__main__":
    test_function_response()
