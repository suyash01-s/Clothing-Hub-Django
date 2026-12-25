from django.urls import path

from . import panel_views as panel
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("men/", views.men, name="men"),
    path("women/", views.women, name="women"),
    path("product/<int:pk>/", views.product_detail, name="product_detail"),
    path("cart/", views.cart_view, name="cart"),
    path("cart/add/<int:pk>/", views.cart_add, name="cart_add"),
    path("cart/remove/", views.cart_remove, name="cart_remove"),
    path("shipping/", views.shipping, name="shipping"),
    path("receipt/<int:pk>/", views.receipt, name="receipt"),
    path("payment/<int:pk>/", views.payment, name="payment"),
    path("thank-you/", views.thank_you, name="thank_you"),
    path("contact/", views.contact, name="contact"),
    path("supplier/", views.supplier, name="supplier"),
    path("signup/", views.signup_view, name="signup"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("profile/", views.profile, name="profile"),
    path("panel/login/", panel.panel_login, name="panel_login"),
    path("panel/", panel.dashboard, name="dashboard"),
    path("panel/orders/", panel.orders, name="panel_orders"),
    path("panel/orders/<int:pk>/status/", panel.order_status, name="order_status"),
    path("panel/products/", panel.products, name="panel_products"),
    path("panel/products/<int:pk>/delete/", panel.product_delete, name="product_delete"),
]
