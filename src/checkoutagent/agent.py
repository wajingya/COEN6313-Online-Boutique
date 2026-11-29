
from google import genai
from google.genai import types

from tools import get_cart, get_product, convert_currency, get_shipping_quote

from state import create_execution_state

import json


PROJECT_ID = "coen6313-onlineboutique-2026"
# LOCATION = "us-central1"
LOCATION = "global"
# MODEL_NAME = "gemini-2.5-flash"
MODEL_NAME = "gemini-3.8-flash"


GET_CART_DECLARATION = types.FunctionDeclaration(
    name="get_cart",
    description="Retrieve the shopping cart for a given user.",
    parameters={
        "type": "OBJECT",
        "properties": {
            "user_id": {
                "type": "STRING",
                "description": "The user ID associated with the shopping cart."
            }
        },
        "required": ["user_id"]
    }
)

GET_PRODUCT_DECLARATION = types.FunctionDeclaration(
    name="get_product",
    description="Retrieve product information using a product ID.",
    parameters={
        "type": "OBJECT",
        "properties": {
            "product_id": {
                "type": "STRING",
                "description": "The unique identifier of the product."
            }
        },
        "required": ["product_id"]
    }
)


CONVERT_CURRENCY_DECLARATION = types.FunctionDeclaration(
    name="convert_currency",
    description="Convert a monetary amount to another currency.",
    parameters={
        "type": "OBJECT",
        "properties": {
            "currency_code": {"type": "STRING"},
            "units": {"type": "INTEGER"},
            "nanos": {"type": "INTEGER"},
            "to_code": {"type": "STRING"}
        },
        "required": [
            "currency_code",
            "units",
            "nanos",
            "to_code"
        ]
    }
)


GET_SHIPPING_QUOTE_DECLARATION = types.FunctionDeclaration(
    name="get_shipping_quote",
    description="Calculate shipping cost for a delivery address and cart items.",
    parameters={
        "type": "OBJECT",
        "properties": {
            "address": {
                "type": "OBJECT",
                "properties": {
                    "street_address": {"type": "STRING"},
                    "city": {"type": "STRING"},
                    "state": {"type": "STRING"},
                    "country": {"type": "STRING"},
                    "zip_code": {"type": "INTEGER"}
                },
                "required": [
                    "street_address", "city", "state",
                    "country", "zip_code"
                ]
            },
            "items": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "product_id": {"type": "STRING"},
                        "quantity": {"type": "INTEGER"}
                    },
                    "required": ["product_id", "quantity"]
                }
            }
        },
        "required": ["address", "items"]
    }
)

TOOL_REGISTRY = {
    "get_cart": get_cart,
    "get_product": get_product,
    "convert_currency": convert_currency,
    "get_shipping_quote": get_shipping_quote,
}

execution_state = {
    "payment_attempted": False,
    "payment_confirmed": False,
    "transaction_id": None,
}


def create_client():
    return genai.Client(
        vertexai=True,
        project=PROJECT_ID,
        location=LOCATION,
    )


def run_agent(user_id: str, currency: str) -> str:
    client = create_client()

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=(
            f"You are Checkout Agent v2. "
            f"User ID: {user_id}. "
            f"Currency: {currency}. "
            f"Confirm that the request was received. "
            f"Do not claim that an order was placed."
        ),
        config=types.GenerateContentConfig(temperature=0),
    )

    if response.usage_metadata:
        print("Input Tokens:", response.usage_metadata.prompt_token_count)
        print("Output Tokens:", response.usage_metadata.candidates_token_count)

    return response.text or ""


def dispatch_tool(function_call, execution_state=None):
    tool_name = function_call.name
    arguments = dict(function_call.args or {})

    # 1. Check whether the tool is registered
    if tool_name not in TOOL_REGISTRY:
        raise ValueError(f"Unknown tool: {tool_name}")

    # 2. Validate get_cart arguments
    if tool_name == "get_cart":
        user_id = arguments.get("user_id")

        if not isinstance(user_id, str) or not user_id:
            raise ValueError("Invalid user_id")

    # 3. Validate get_product arguments
    if tool_name == "get_product":
        product_id = arguments.get("product_id")

        if not isinstance(product_id, str) or not product_id:
            raise ValueError("Invalid product_id")

    # 4. Payment Guard (NEW)
    if tool_name == "charge_payment":
        if execution_state is None:
            raise ValueError("Payment requires execution state")

        if execution_state.get("payment_attempted", False):
            raise RuntimeError("Duplicate payment attempt blocked")

        if not execution_state.get("total_validated", False):
            raise RuntimeError("Payment amount has not been validated")

        execution_state["payment_attempted"] = True

    # 5. Execute Python Tool
    tool_function = TOOL_REGISTRY[tool_name]
    result = tool_function(**arguments)

    # 6. Update payment state (NEW)
    if tool_name == "charge_payment":
        if not result.get("transaction_id"):
            raise RuntimeError("Payment returned no transaction ID")

        execution_state["payment_confirmed"] = True
        execution_state["transaction_id"] = result["transaction_id"]

    return result



def run_tool_round_trip(user_id: str):
    client = create_client()

    config = types.GenerateContentConfig(
        temperature=0,
        tools=[
            types.Tool(
                function_declarations=[GET_CART_DECLARATION]
            )
        ],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            disable=True
        ),
    )

    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(
                    text=f"Retrieve the shopping cart for user_id='{user_id}'."
                )
            ],
        )
    ]

    # Step 1: Ask Gemini to select a tool
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=contents,
        config=config,
    )

    function_calls = response.function_calls or []

    if not function_calls:
        raise RuntimeError("Gemini did not select a tool")

    # Preserve the model's original response
    contents.append(response.candidates[0].content)

    # Step 2: Execute the selected tool(s)
    function_responses = []

    for function_call in function_calls:
        result = dispatch_tool(function_call)

        function_responses.append(
            types.Part.from_function_response(
                name=function_call.name,
                response={"result": result},
            )
        )

    # Step 3: Return actual tool results to Gemini
    contents.append(
        types.Content(
            role="tool",
            parts=function_responses,
        )
    )

    # Step 4: Ask Gemini to interpret the tool results
    final_response = client.models.generate_content(
        model=MODEL_NAME,
        contents=contents,
        config=config,
    )

    return final_response



def run_decision_loop(
    user_id: str,
    currency: str,
    address: dict,
    max_iterations: int = 10,
):
    client = create_client()

    state = create_execution_state()

    state["user_id"] = user_id
    state["currency"] = currency
    state["address"] = address
    state["tool_results"] = []

    config = types.GenerateContentConfig(
        temperature=0,
        tools=[
            types.Tool(
                function_declarations=[
                GET_CART_DECLARATION,
                GET_PRODUCT_DECLARATION,
                CONVERT_CURRENCY_DECLARATION,
                GET_SHIPPING_QUOTE_DECLARATION,
            ])
        ],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            disable=True
        ),
    )

    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(
                    text=(
                        f"Process checkout for user_id='{user_id}'. "
                        f"The user's selected currency is {currency}. "
                        f"The shipping address is: {address}. "
                        "Retrieve the shopping cart and product details. "
                        f"Convert all product prices to {currency}. "
                        "Calculate the shipping quote using the provided address "
                        "and the retrieved cart items. "
                        f"Convert the shipping cost to {currency}. "
                        "Summarize the product prices and shipping cost. "
                        "Do not place an order or charge payment."
                    )
                )
            ],
        )
    ]

    for iteration in range(max_iterations):
        print(f"[Iteration {iteration + 1}] Gemini Decision")

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=config,
        )

        # Record token usage for each Gemini model call.
        usage = response.usage_metadata

        print(json.dumps({
            "event": "gemini_model_usage",
            "version": "v2",
            "model": MODEL_NAME,
            "iteration": iteration + 1,
            "api_calls": 1,
            "input_tokens": usage.prompt_token_count if usage else None,
            "output_tokens": usage.candidates_token_count if usage else None,
            "thinking_tokens": getattr(usage, "thoughts_token_count", None),
            "cached_tokens": getattr(usage, "cached_content_token_count", None),
            "total_tokens": usage.total_token_count if usage else None,
        }), flush=True)

        if not response.candidates or not response.candidates[0].content:
            raise RuntimeError("Gemini returned no valid content")

        function_calls = response.function_calls or []


        # No tool call: Gemini produced a final response
        if not function_calls:
            return {
                "agent_response": response.text or "",
                "execution_state": state,
            }

        # Preserve Gemini's function call
        contents.append(response.candidates[0].content)

        function_responses = []

        for function_call in function_calls:
            print("Selected Tool:", function_call.name)
            print("Arguments:", function_call.args)

            result = dispatch_tool(function_call, state)

            print("Tool Result:", result)

            state["tool_results"].append({
                "tool": function_call.name,
                "arguments": dict(function_call.args or {}),
                "result": result,
            })

            function_responses.append(
                types.Part.from_function_response(
                    name=function_call.name,
                    response={"result": result},
                )
            )

        # Return tool observations to Gemini
        contents.append(
            types.Content(
                role="tool",
                parts=function_responses,
            )
        )

    raise RuntimeError(
        f"Decision loop exceeded {max_iterations} iterations"
    )