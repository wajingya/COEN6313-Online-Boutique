
from tools import convert_currency

import pytest

@pytest.mark.integration
def test_convert_currency():
    result = convert_currency(
        currency_code="USD",
        units=19,
        nanos=990000000,
        to_code="CAD",
    )

    print("Converted Price:", result)


if __name__ == "__main__":
    test_convert_currency()
