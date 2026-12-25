from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from . import cart
from .forms import ContactForm, ShippingForm, SignupForm, SupplierForm
from .models import Order, Product


def home(request):
    return render(request, "store/home.html", {"products": Product.objects.filter(featured=True)})


def men(request):
    products = Product.objects.filter(category=Product.MEN, featured=False)
    return render(request, "store/men.html", {"products": products})


def women(request):
    products = Product.objects.filter(category=Product.WOMEN, featured=False)
    return render(request, "store/women.html", {"products": products})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    others = list(Product.objects.filter(category=product.category).exclude(pk=pk)[:7])
    return render(request, "store/product_detail.html",
                  {"product": product, "thumbs": others[:4], "related": others[4:]})


def cart_view(request):
    return render(request, "store/cart.html", {"lines": cart.lines(request.session)})


@require_POST
def cart_add(request, pk):
    product = get_object_or_404(Product, pk=pk)
    try:
        quantity = max(1, min(int(request.POST.get("quantity", 1)), cart.MAX_QTY))
    except ValueError:
        quantity = 1
    size = request.POST.get("size", "")
    if size not in ("S", "M", "L", "XL", "XXL"):
        size = ""
    cart.add(request.session, product.pk, quantity, size)
    messages.success(request, f"{product.name} added to your cart.")
    return redirect("cart")


@require_POST
def cart_remove(request):
    cart.remove(request.session, request.POST.get("key", ""))
    return redirect("cart")


@login_required
def shipping(request):
    lines = cart.lines(request.session)
    if not lines:
        messages.info(request, "Your cart is empty.")
        return redirect("cart")

    # Reuse the unpaid order if the shopper came back to change the address.
    pending = Order.objects.filter(
        pk=request.session.get("order_id"), user=request.user, status="Awaiting payment").first()
    form = ShippingForm(request.POST or None, instance=pending)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            order = form.save(commit=False)
            order.user = request.user
            order.save()
            order.items.all().delete()
            for line in lines:
                order.items.create(name=line["product"].name, price=line["product"].price,
                                   quantity=line["quantity"], size=line["size"])
        request.session["order_id"] = order.pk
        return redirect("receipt", pk=order.pk)
    return render(request, "store/shipping.html", {"form": form})


def _own_order(request, pk):
    return get_object_or_404(Order, pk=pk, user=request.user)


def _confirm(request, order, method):
    order.payment_method = method
    order.status = "Processing"
    order.save(update_fields=["payment_method", "status"])
    cart.clear(request.session)
    request.session.pop("order_id", None)
    return redirect("thank_you")


@login_required
def receipt(request, pk):
    order = _own_order(request, pk)
    if request.method == "POST" and order.status == "Awaiting payment":
        return _confirm(request, order, "Cash on Delivery")
    return render(request, "store/receipt.html", {"order": order})


@login_required
def payment(request, pk):
    """Demo payment. Card and UPI inputs have no name, so they never reach the server."""
    order = _own_order(request, pk)
    if order.status != "Awaiting payment":
        return redirect("receipt", pk=order.pk)
    if request.method == "POST":
        return _confirm(request, order, "Online (demo)")
    return render(request, "store/payment.html", {"order": order})


def thank_you(request):
    return render(request, "store/thank.html")


def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Thank you for contacting us!")
        return redirect("contact")
    return render(request, "store/contact.html", {"form": form})


def supplier(request):
    form = SupplierForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Form submitted successfully!")
        return redirect("supplier")
    return render(request, "store/supplier.html", {"form": form})


def _next_url(request):
    url = request.POST.get("next") or request.GET.get("next") or ""
    if url_has_allowed_host_and_scheme(url, {request.get_host()}, request.is_secure()):
        return url
    return "home"


def signup_view(request):
    form = SignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        messages.success(request, "Sign-up successful!")
        return redirect(_next_url(request))
    return render(request, "accounts/signup.html", {"form": form, "next": request.GET.get("next", "")})


def login_view(request):
    error = ""
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = (authenticate(request, username=username, password=password)
                or authenticate(request, username=username.lower(), password=password))
        if user:
            login(request, user)
            return redirect(_next_url(request))
        error = "Invalid username or password. Please try again."
    next_url = request.POST.get("next") or request.GET.get("next", "")
    return render(request, "accounts/login.html", {"error": error, "next": next_url})


@require_POST
def logout_view(request):
    logout(request)
    return redirect("home")


@login_required
def profile(request):
    orders = request.user.orders.prefetch_related("items")
    return render(request, "accounts/profile.html", {"orders": orders})
