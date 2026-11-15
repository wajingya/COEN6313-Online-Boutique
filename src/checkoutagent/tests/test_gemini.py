
from agent import create_client, MODEL_NAME
from google.genai import types

import pytest

@pytest.mark.integration
def test_gemini():
    client = create_client()

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents="Reply with exactly: Checkout Agent v2 connected.",
        config=types.GenerateContentConfig(
            temperature=0
        ),
    )

    print("Gemini Response:", response.text)

    if response.usage_metadata:
        print("Input Tokens:", response.usage_metadata.prompt_token_count)
        print("Output Tokens:", response.usage_metadata.candidates_token_count)


if __name__ == "__main__":
    test_gemini()
