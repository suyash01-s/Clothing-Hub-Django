"""Shopping cart kept in the session as {"<product_id>|<size>": quantity}."""
from .models import Product

KEY = "cart"
MAX_QTY = 10


def add(session, product_id, quantity=1, size=""):
    cart = session.get(KEY, {})
    key = f"{product_id}|{size}"
    cart[key] = min(cart.get(key, 0) + quantity, MAX_QTY)
    session[KEY] = cart


def remove(session, key):
    cart = session.get(KEY, {})
    cart.pop(key, None)
    session[KEY] = cart


def clear(session):
    session.pop(KEY, None)


def lines(session):
    cart = session.get(KEY, {})
    products = Product.objects.in_bulk([int(k.split("|")[0]) for k in cart])
    result = []
    for key, quantity in cart.items():
        product_id, size = key.split("|", 1)
        product = products.get(int(product_id))
        if product:  # skip products the admin has deleted
            result.append({"key": key, "product": product, "quantity": quantity, "size": size})
    return result
