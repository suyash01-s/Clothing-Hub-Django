from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password

from .models import ContactMessage, Order, Product, Supplier


class SignupForm(forms.Form):
    name = forms.CharField(max_length=100)
    email = forms.EmailField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean(self):
        data = super().clean()
        password = data.get("password")
        if password:
            if password != data.get("confirm_password"):
                raise forms.ValidationError("Passwords do not match.")
            validate_password(password)
        return data

    def save(self):
        data = self.cleaned_data
        return User.objects.create_user(
            username=data["email"], email=data["email"],
            password=data["password"], first_name=data["name"][:150],
        )


class ShippingForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["full_name", "address", "city", "state", "zip_code", "country", "phone", "shipping_method"]


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "message"]


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = "__all__"


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "price", "category", "quantity", "image"]
