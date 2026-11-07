
from unittest.mock import patch, MagicMock

from tools import ship_order


def test_ship_order():
    address = {
        "street_address": "1600 Amphitheatre Parkway",
        "city": "Mountain View",
        "state": "CA",
        "country": "United States",
        "zip_code": 94043,
    }

    items = [
        {"product_id": "OLJCESPC7Z", "quantity": 1}
    ]

    with patch("tools.grpc.insecure_channel") as mock_channel:
        with patch("tools.demo_pb2_grpc.ShippingServiceStub") as mock_stub:
            mock_stub.return_value.ShipOrder.return_value.tracking_id = (
                "MOCK-TRACKING-001"
            )

            result = ship_order(address, items)

    assert result["tracking_id"] == "MOCK-TRACKING-001"
    assert result["success"] is True

    print("ShipOrder Mock Test Passed:", result)


if __name__ == "__main__":
    test_ship_order()
