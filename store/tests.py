from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Order, Product


class StoreTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_products", verbosity=0)

    def test_public_pages_load(self):
        for name in ["home", "men", "women", "cart", "contact", "supplier", "signup",
                     "login", "thank_you", "panel_login"]:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)
        product = Product.objects.first()
        self.assertEqual(self.client.get(reverse("product_detail", args=[product.pk])).status_code, 200)

    def test_signup_and_checkout(self):
        product = Product.objects.get(name="Green Printed Shirt")
        self.client.post(reverse("cart_add", args=[product.pk]), {"quantity": 2})
        self.client.post(reverse("signup"), {
            "name": "Test User", "email": "test@example.com",
            "password": "Sunflower-482", "confirm_password": "Sunflower-482"})
        response = self.client.post(reverse("shipping"), {
            "full_name": "Test User", "address": "Saat Rasta", "city": "Solapur",
            "state": "Maharashtra", "zip_code": "413224", "country": "India",
            "phone": "9999999999", "shipping_method": "standard"})
        order = Order.objects.get()
        self.assertRedirects(response, reverse("receipt", args=[order.pk]))
        self.assertEqual(order.subtotal, 998)
        self.assertContains(self.client.get(reverse("payment", args=[order.pk])), "Secure Checkout")
        self.client.post(reverse("payment", args=[order.pk]))
        order.refresh_from_db()
        self.assertEqual(order.status, "Processing")
        self.assertContains(self.client.get(reverse("profile")), "Green Printed Shirt")

    def test_panel_is_staff_only(self):
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 302)
        self.client.force_login(User.objects.create_user("boss", password="x", is_staff=True))
        for name in ["dashboard", "panel_orders", "panel_products"]:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_other_users_cannot_see_an_order(self):
        owner = User.objects.create_user("a", password="x")
        order = Order.objects.create(user=owner, full_name="A", address="x", city="x",
                                     state="x", zip_code="1", country="x", phone="1")
        self.client.force_login(User.objects.create_user("b", password="x"))
        self.assertEqual(self.client.get(reverse("receipt", args=[order.pk])).status_code, 404)
