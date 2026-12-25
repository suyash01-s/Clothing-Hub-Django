from django.contrib import admin

from .models import ContactMessage, Order, OrderItem, Product, Supplier


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "quantity", "featured")
    list_filter = ("category", "featured")
    search_fields = ("name",)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "status", "payment_method", "created")
    list_filter = ("status",)
    inlines = [OrderItemInline]


admin.site.register([ContactMessage, Supplier])
