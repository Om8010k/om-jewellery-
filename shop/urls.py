from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Home
    path("", views.home, name="home"),

    # Products
    path("collections/", views.collections, name="collections"),
    path("product/<int:id>/", views.product_detail, name="product_detail"),

    # Contact
    path("contact/", views.contact, name="contact"),

    # Authentication
    path("signup/", views.signup, name="signup"),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="shop/login.html"
        ),
        name="login",
    ),
    path(
        "logout/",
        auth_views.LogoutView.as_view(
            next_page="home"
        ),
        name="logout",
    ),

    # Cart
    path("cart/", views.view_cart, name="view_cart"),
    path(
        "cart/add/<int:product_id>/",
        views.add_to_cart,
        name="add_to_cart",
    ),
    path(
        "cart/remove/<int:item_id>/",
        views.remove_from_cart,
        name="remove_from_cart",
    ),
    path(
        "cart/update/<int:item_id>/",
        views.update_cart_quantity,
        name="update_cart_quantity",
    ),

    # Checkout
    path(
        "checkout/",
        views.checkout,
        name="checkout",
    ),
    path(
        "order/success/<int:order_id>/",
        views.order_success,
        name="order_success",
    ),

    # ==========================
    # Wishlist
    # ==========================
    path(
        "wishlist/",
        views.wishlist,
        name="wishlist",
    ),

    path(
        "wishlist/toggle/<int:product_id>/",
        views.toggle_wishlist,
        name="toggle_wishlist",
    ),
]