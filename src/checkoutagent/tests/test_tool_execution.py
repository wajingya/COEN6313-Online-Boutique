
from agent import (
    create_client,
    MODEL_NAME,
    GET_CART_DECLARATION,
    dispatch_tool,
)
from google.genai import types

import pytest

@pytest.mark.integration
def test_tool_execution():
    client = create_client()

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=(
            "Process a checkout request for user_id='demo-user-001'. "
            "Retrieve the shopping cart first."
        ),
        config=types.GenerateContentConfig(
            temperature=0,
            tools=[
                types.Tool(
                    function_declarations=[GET_CART_DECLARATION]
                )
            ],
            automatic_function_calling=types.AutomaticFunctionCallingConfig(
                disable=True
            ),
        ),
    )

    function_calls = response.function_calls or []

    if not function_calls:
        raise RuntimeError("Gemini did not select a tool")

    for function_call in function_calls:
        print("Selected Tool:", function_call.name)
        print("Arguments:", function_call.args)

        result = dispatch_tool(function_call)
        print("Tool Result:", result)


if __name__ == "__main__":
    test_tool_execution()
