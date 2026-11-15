
from agent import create_client, MODEL_NAME, GET_CART_DECLARATION
from google.genai import types

import pytest

@pytest.mark.integration
def test_tool_selection():
    client = create_client()

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=(
            "You are processing a checkout request for "
            "user_id='demo-user-001'. "
            "Retrieve the user's shopping cart before proceeding."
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

    for function_call in response.function_calls or []:
        print("Selected Tool:", function_call.name)
        print("Arguments:", function_call.args)


if __name__ == "__main__":
    test_tool_selection()
