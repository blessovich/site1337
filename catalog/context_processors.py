from .cart import build_cart_items, get_cart


def cart_summary(request):
    cart = get_cart(request)
    summary = build_cart_items(cart)
    return {
        "cart_total_sum": summary["total_sum"],
        "cart_total_qty": summary["total_qty"],
        "cart_distinct": summary["distinct"],
    }
