
from tools import get_product


def test_get_product():
    product = get_product("OLJCESPC7Z")
    print("Product:", product)


if __name__ == "__main__":
    test_get_product()
