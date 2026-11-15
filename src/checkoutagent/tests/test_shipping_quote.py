
from tools import get_shipping_quote

import pytest

@pytest.mark.integration
def test_shipping_quote():
    address = {
        "street_address": "1600 Amphitheatre Parkway",
        "city": "Mountain View",
        "state": "CA",
        "country": "United States",
        "zip_code": 94043
    }

    items = [
        {
            "product_id": "OLJCESPC7Z",
            "quantity": 1
        }
    ]

    result = get_shipping_quote(
        address=address,
        items=items
    )

    print("Shipping Quote:", result)


if __name__ == "__main__":
    test_shipping_quote()
