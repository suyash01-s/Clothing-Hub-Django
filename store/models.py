from decimal import Decimal, ROUND_HALF_UP

from django.conf import settings
from django.db import models
from django.templatetags.static import static


class Product(models.Model):
    MEN, WOMEN = "men", "women"
    CATEGORIES = [(MEN, "Men's Clothing"), (WOMEN, "Women's Clothing")]

    name = models.CharField(max_length=100)
    price = models.PositiveIntegerField(help_text="Price in rupees")
    category = models.CharField(max_length=10, choices=CATEGORIES)
    image = models.CharField(max_length=500, help_text="Path inside static/ or a full image URL")
    quantity = models.PositiveIntegerField(default=10)
    featured = models.BooleanField(default=False, help_text="Show on the home page")

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name

    @property
    def image_url(self):
        if self.image.startswith(("http://", "https://")):
            return self.image
        return static(self.image)


class Order(models.Model):
    STATUSES = [(s, s) for s in ("Awaiting payment", "Processing", "Shipped", "Delivered")]
    SHIPPING = [
        ("standard", "Standard Shipping (5-7 days)"),
        ("express", "Express Shipping (2-3 days)"),
        ("overnight", "Overnight Shipping (1 day)"),
    ]
    TAX_RATE = Decimal("0.08")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    full_name = models.CharField(max_length=100)
    address = models.CharField(max_length=250)
    city = models.CharField(max_length=80)
    state = models.CharField(max_length=80)
    zip_code = models.CharField(max_length=12)
    country = models.CharField(max_length=80)
    phone = models.CharField(max_length=20)
    shipping_method = models.CharField(max_length=10, choices=SHIPPING, default="standard")
    payment_method = models.CharField(max_length=20, blank=True)
    status = models.CharField(max_length=20, choices=STATUSES, default="Awaiting payment")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return f"Order {self.pk}"

    @property
    def subtotal(self):
        return sum((item.total for item in self.items.all()), 0)

    @property
    def tax(self):
        return (self.subtotal * self.TAX_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @property
    def total(self):
        return self.subtotal + self.tax

    @property
    def item_count(self):
        return sum(item.quantity for item in self.items.all())


class OrderItem(models.Model):
    """Name and price are copied so old receipts stay correct if a product changes."""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    name = models.CharField(max_length=100)
    price = models.PositiveIntegerField()
    quantity = models.PositiveIntegerField()
    size = models.CharField(max_length=10, blank=True)

    @property
    def total(self):
        return self.price * self.quantity


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} <{self.email}>"


class Supplier(models.Model):
    supplier_name = models.CharField(max_length=100)
    contact_person = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    product_name = models.TextField()
    product_quantity = models.PositiveIntegerField()

    def __str__(self):
        return self.supplier_name
