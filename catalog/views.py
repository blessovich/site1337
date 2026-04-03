from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .cart import build_cart_items, get_cart, save_cart
from .models import Category, Product


def home(request):
    categories = Category.objects.all()
    return render(request, "catalog/home.html", {"categories": categories})


def category_list(request):
    categories = Category.objects.all()
    return render(request, "catalog/category_list.html", {"categories": categories})


def product_list_by_category(request, slug):
    catalog_obj = get_object_or_404(Category, slug=slug)
    qs = Product.objects.filter(category=catalog_obj, is_active=True)
    qs = qs.select_related("category").prefetch_related("images")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(description__icontains=q))

    min_price = request.GET.get("min_price", "").strip()
    max_price = request.GET.get("max_price", "").strip()

    try:
        if min_price:
            qs = qs.filter(price__gte=Decimal(min_price))
        if max_price:
            qs = qs.filter(price__lte=Decimal(max_price))
    except (InvalidOperation, ValueError):
        pass

    if request.GET.get("in_stock") == "1":
        qs = qs.filter(stock__gt=0)

    sort = request.GET.get("sort", "")
    if sort == "price_asc":
        qs = qs.order_by("price")
    elif sort == "price_desc":
        qs = qs.order_by("-price")
    elif sort == "new":
        qs = qs.order_by("-id")
    else:
        qs = qs.order_by("name")

    paginator = Paginator(qs, 8)
    page_obj = paginator.get_page(request.GET.get("page"))

    params = request.GET.copy()
    params.pop("page", None)
    qs_params = params.urlencode()

    return render(
        request,
        "catalog/product_list.html",
        {
            "catalog": catalog_obj,
            "page_obj": page_obj,
            "qs_params": qs_params,
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("category").prefetch_related("images"),
        slug=slug,
        is_active=True,
    )
    main_image = product.images.filter(is_main=True).first()
    if main_image is None:
        main_image = product.images.first()
    return render(
        request,
        "catalog/product_detail.html",
        {"product": product, "main_image": main_image},
    )


def cart_detail(request):
    cart = get_cart(request)
    summary = build_cart_items(cart)
    return render(
        request,
        "catalog/cart_detail.html",
        {
            "items": summary["items"],
            "total_sum": summary["total_sum"],
            "total_qty": summary["total_qty"],
            "distinct": summary["distinct"],
        },
    )


def cart_add(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    cart = get_cart(request)
    pid = str(product.id)

    if product.stock <= 0:
        messages.warning(request, "Нет в наличии.")
        return redirect("catalog:cart_detail")

    current_qty = cart.get(pid, 0)
    if current_qty >= product.stock:
        messages.warning(request, "Нельзя добавить больше, чем есть на складе.")
        return redirect("catalog:cart_detail")

    cart[pid] = current_qty + 1
    save_cart(request, cart)
    messages.success(request, "Товар добавлен в корзину.")
    return redirect("catalog:cart_detail")


def cart_remove(request, product_id):
    cart = get_cart(request)
    pid = str(product_id)
    if pid in cart:
        cart.pop(pid, None)
        save_cart(request, cart)
    return redirect("catalog:cart_detail")


def cart_increase(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    cart = get_cart(request)
    pid = str(product.id)

    if product.stock <= 0:
        messages.warning(request, "Нет в наличии.")
        return redirect("catalog:cart_detail")

    current_qty = cart.get(pid, 0)
    if current_qty >= product.stock:
        messages.warning(request, "Нельзя добавить больше, чем есть на складе.")
        return redirect("catalog:cart_detail")

    cart[pid] = current_qty + 1
    save_cart(request, cart)
    return redirect("catalog:cart_detail")


def cart_decrease(request, product_id):
    cart = get_cart(request)
    pid = str(product_id)
    if pid in cart:
        if cart[pid] <= 1:
            cart.pop(pid, None)
        else:
            cart[pid] -= 1
        save_cart(request, cart)
    return redirect("catalog:cart_detail")
