"""The custom admin panel (your admindash.html and product.html)."""
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ProductForm
from .models import Order, Product

staff_only = user_passes_test(lambda u: u.is_active and u.is_staff, login_url="panel_login")


def panel_login(request):
    error = False
    if request.method == "POST":
        user = authenticate(request, username=request.POST.get("username", ""),
                            password=request.POST.get("password", ""))
        if user and user.is_staff:
            login(request, user)
            return redirect("dashboard")
        error = True
    return render(request, "panel/login.html", {"error": error})


@staff_only
def dashboard(request):
    orders = list(Order.objects.select_related("user").prefetch_related("items"))
    paid = [o for o in orders if o.status != "Awaiting payment"]
    stats = {
        "orders": len(orders),
        "sales": sum(o.total for o in paid),
        "customers": len({o.user_id for o in orders}),
        "pending": sum(o.status != "Delivered" for o in orders),
    }
    return render(request, "panel/dashboard.html", {"stats": stats, "orders": orders[:8]})


@staff_only
def orders(request):
    all_orders = Order.objects.select_related("user").prefetch_related("items")
    return render(request, "panel/orders.html", {"orders": all_orders, "statuses": Order.STATUSES})


@staff_only
@require_POST
def order_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    status = request.POST.get("status")
    if status in dict(Order.STATUSES):
        order.status = status
        order.save(update_fields=["status"])
    return redirect("panel_orders")


@staff_only
def products(request):
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Product added.")
        return redirect("panel_products")
    return render(request, "panel/products.html", {"form": form, "products": Product.objects.all()})


@staff_only
@require_POST
def product_delete(request, pk):
    get_object_or_404(Product, pk=pk).delete()
    return redirect("panel_products")
