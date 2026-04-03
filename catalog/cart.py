from decimal import Decimal

from .models import Product


def get_cart(request):
    cart = request.session.get("cart")
    if not isinstance(cart, dict):
        cart = {}
    return cart


def save_cart(request, cart):
    request.session["cart"] = cart
    request.session.modified = True


def build_cart_items(cart):
    product_ids = [int(pid) for pid in cart.keys() if str(pid).isdigit()]
    products = Product.objects.filter(id__in=product_ids, is_active=True)
    product_map = {str(p.id): p for p in products}

    items = []
    total_sum = Decimal("0")
    total_qty = 0
    distinct = 0

    for pid, qty in cart.items():
        product = product_map.get(pid)
        if not product:
            continue
        distinct += 1
        total_qty += qty
        line_total = product.price * qty
        total_sum += line_total
        items.append(
            {
                "product": product,
                "quantity": qty,
                "line_total": line_total,
            }
        )

    return {
        "items": items,
        "total_sum": total_sum,
        "total_qty": total_qty,
        "distinct": distinct,
    }
