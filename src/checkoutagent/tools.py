
import os
import grpc

from genproto import demo_pb2, demo_pb2_grpc


CART_SERVICE_ADDR = os.getenv(
    "CART_SERVICE_ADDR",
    "localhost:7070"
)


def get_cart(user_id: str) -> dict:
    if not user_id:
        raise ValueError("user_id cannot be empty")

    with grpc.insecure_channel(CART_SERVICE_ADDR) as channel:
        stub = demo_pb2_grpc.CartServiceStub(channel)

        request = demo_pb2.GetCartRequest(
            user_id=user_id
        )

        response = stub.GetCart(request, timeout=10)

        items = [
            {
                "product_id": item.product_id,
                "quantity": item.quantity
            }
            for item in response.items
        ]

        return {
            "user_id": user_id,
            "items": items
        }



PRODUCT_CATALOG_ADDR = os.getenv(
    "PRODUCT_CATALOG_SERVICE_ADDR",
    "localhost:3550"
)


def get_product(product_id: str) -> dict:
    if not isinstance(product_id, str) or not product_id:
        raise ValueError("Invalid product_id")

    with grpc.insecure_channel(PRODUCT_CATALOG_ADDR) as channel:
        stub = demo_pb2_grpc.ProductCatalogServiceStub(channel)

        request = demo_pb2.GetProductRequest(
            id=product_id
        )

        product = stub.GetProduct(request, timeout=10)

        return {
            "product_id": product.id,
            "name": product.name,
            "description": product.description,
            "price_usd": {
                "currency_code": product.price_usd.currency_code,
                "units": product.price_usd.units,
                "nanos": product.price_usd.nanos,
            },
        }



CURRENCY_SERVICE_ADDR = os.getenv(
    "CURRENCY_SERVICE_ADDR",
    "localhost:7000"
)


def convert_currency(
    currency_code: str,
    units: int,
    nanos: int,
    to_code: str,
) -> dict:

    if not currency_code or not to_code:
        raise ValueError("Currency code cannot be empty")

    money = demo_pb2.Money(
        currency_code=currency_code,
        units=units,
        nanos=nanos,
    )

    request = demo_pb2.CurrencyConversionRequest(
        to_code=to_code,
    )

    getattr(request, "from").CopyFrom(money)

    with grpc.insecure_channel(CURRENCY_SERVICE_ADDR) as channel:
        stub = demo_pb2_grpc.CurrencyServiceStub(channel)
        result = stub.Convert(request, timeout=10)

    return {
        "currency_code": result.currency_code,
        "units": result.units,
        "nanos": result.nanos,
    }



SHIPPING_SERVICE_ADDR = os.getenv(
    "SHIPPING_SERVICE_ADDR",
    "localhost:50051"
)


def get_shipping_quote(address: dict, items: list) -> dict:
    if not address or not items:
        raise ValueError("Address and items cannot be empty")

    shipping_address = demo_pb2.Address(**address)

    cart_items = [
        demo_pb2.CartItem(
            product_id=item["product_id"],
            quantity=item["quantity"]
        )
        for item in items
    ]

    request = demo_pb2.GetQuoteRequest(
        address=shipping_address,
        items=cart_items
    )

    with grpc.insecure_channel(SHIPPING_SERVICE_ADDR) as channel:
        stub = demo_pb2_grpc.ShippingServiceStub(channel)
        response = stub.GetQuote(request, timeout=10)

    return {
        "currency_code": response.cost_usd.currency_code,
        "units": response.cost_usd.units,
        "nanos": response.cost_usd.nanos
    }



PAYMENT_SERVICE_ADDR = os.getenv(
    "PAYMENT_SERVICE_ADDR",
    "localhost:50052"
)


def charge_payment(amount: dict, credit_card: dict) -> dict:
    if not amount or not credit_card:
        raise ValueError("Amount and credit card cannot be empty")

    payment_amount = demo_pb2.Money(**amount)
    payment_card = demo_pb2.CreditCardInfo(**credit_card)

    request = demo_pb2.ChargeRequest(
        amount=payment_amount,
        credit_card=payment_card,
    )

    with grpc.insecure_channel(PAYMENT_SERVICE_ADDR) as channel:
        stub = demo_pb2_grpc.PaymentServiceStub(channel)
        response = stub.Charge(request, timeout=10)

    if not response.transaction_id:
        raise RuntimeError("Payment returned an empty transaction ID")

    return {
        "transaction_id": response.transaction_id,
        "success": True,
    }



def ship_order(address: dict, items: list) -> dict:
    if not address or not items:
        raise ValueError("Address and items cannot be empty")

    shipping_address = demo_pb2.Address(**address)

    cart_items = [
        demo_pb2.CartItem(
            product_id=item["product_id"],
            quantity=item["quantity"],
        )
        for item in items
    ]

    request = demo_pb2.ShipOrderRequest(
        address=shipping_address,
        items=cart_items,
    )

    with grpc.insecure_channel(SHIPPING_SERVICE_ADDR) as channel:
        stub = demo_pb2_grpc.ShippingServiceStub(channel)
        response = stub.ShipOrder(request, timeout=10)

    if not response.tracking_id:
        raise RuntimeError("Shipping returned an empty tracking ID")

    return {
        "tracking_id": response.tracking_id,
        "success": True,
    }



def empty_cart(user_id: str) -> dict:
    if not isinstance(user_id, str) or not user_id:
        raise ValueError("Invalid user_id")

    request = demo_pb2.EmptyCartRequest(user_id=user_id)

    with grpc.insecure_channel(CART_SERVICE_ADDR) as channel:
        stub = demo_pb2_grpc.CartServiceStub(channel)
        stub.EmptyCart(request, timeout=10)

    return {
        "user_id": user_id,
        "success": True,
    }



EMAIL_SERVICE_ADDR = os.getenv(
    "EMAIL_SERVICE_ADDR",
    "localhost:8080"
)


def send_confirmation(email: str, order: demo_pb2.OrderResult) -> dict:
    if not isinstance(email, str) or not email:
        raise ValueError("Invalid email")

    if not isinstance(order, demo_pb2.OrderResult):
        raise ValueError("Invalid order result")

    request = demo_pb2.SendOrderConfirmationRequest(
        email=email,
        order=order,
    )

    with grpc.insecure_channel(EMAIL_SERVICE_ADDR) as channel:
        stub = demo_pb2_grpc.EmailServiceStub(channel)
        stub.SendOrderConfirmation(request, timeout=10)

    return {
        "success": True,
    }
