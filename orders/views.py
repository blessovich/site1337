from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render

from catalog.cart import build_cart_items, get_cart, save_cart

from .forms import OrderCreateForm
from .models import Order, OrderItem


@transaction.atomic
def checkout(request):
    cart = get_cart(request)
    summary = build_cart_items(cart)

    if not summary["items"]:
        messages.warning(request, "Корзина пустая.")
        return redirect("catalog:cart_detail")

    if request.method == "POST":
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            # Проверка наличия перед оформлением.
            for item in summary["items"]:
                if item["product"].stock < item["quantity"]:
                    messages.warning(request, "Недостаточно товара на складе.")
                    return redirect("catalog:cart_detail")

            order = form.save(commit=False)
            if request.user.is_authenticated:
                order.user = request.user
            order.save()

            for item in summary["items"]:
                product = item["product"]
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=item["quantity"],
                    price=product.price,
                )
                product.stock -= item["quantity"]
                product.save(update_fields=["stock"])

            save_cart(request, {})
            messages.success(request, "Заказ оформлен.")
            if request.user.is_authenticated:
                return redirect("orders:my_orders")
            return redirect("catalog:home")
    else:
        form = OrderCreateForm()

    return render(
        request,
        "orders/checkout.html",
        {"form": form, "summary": summary},
    )


@login_required
def my_orders(request):
    orders = (
        Order.objects.filter(user=request.user)
        .prefetch_related("items", "items__product")
        .order_by("-created_at")
    )
    return render(request, "orders/my_orders.html", {"orders": orders})
