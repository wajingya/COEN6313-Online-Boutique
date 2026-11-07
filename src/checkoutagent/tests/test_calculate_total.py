
from state import calculate_total


def test_calculate_total():
    items = [
        {
            "quantity": 1,
            "cost": {
                "currency_code": "CAD",
                "units": 26,
                "nanos": 749997346,
            },
        }
    ]

    shipping_cost = {
        "currency_code": "CAD",
        "units": 12,
        "nanos": 30138876,
    }

    result = calculate_total(items, shipping_cost)

    print("Calculated Total:", result)

    assert result == {
        "currency_code": "CAD",
        "units": 38,
        "nanos": 780136222,
    }


if __name__ == "__main__":
    test_calculate_total()
