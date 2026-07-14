from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction

from .models import Product, Category, Cart, CartItem, Order, OrderItem, Wishlist
from .forms import SignUpForm, CheckoutForm, ContactForm


# ===========================
# HELPERS
# ===========================

def _get_cart(user):
    """Returns the user's cart, creating one if it doesn't exist yet."""
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


# ===========================
# HOME
# ===========================

def home(request):
    products = Product.objects.filter(is_available=True).select_related("category")
    categories = Category.objects.all()

    return render(request, "shop/home.html", {
        "products": products,
        "categories": categories,
    })


# ===========================
# COLLECTIONS
# ===========================

def collections(request):
    categories = Category.objects.all()
    category_id = request.GET.get("category")
    search_query = request.GET.get("search")

    products = Product.objects.filter(is_available=True).select_related("category")

    if category_id:
        products = products.filter(category_id=category_id)

    if search_query:
        products = products.filter(name__icontains=search_query)

    return render(request, "shop/collections.html", {
        "categories": categories,
        "products": products,
        "selected_category": int(category_id) if category_id else None,
        "search_query": search_query,
    })


# ===========================
# PRODUCT DETAIL
# ===========================

def product_detail(request, id):
    product = get_object_or_404(Product.objects.select_related("category"), id=id)

    related_products = Product.objects.filter(
        category=product.category, is_available=True
    ).exclude(id=product.id)[:4]

    wishlist_product_ids = []
    if request.user.is_authenticated:
        wishlist_product_ids = list(
            Wishlist.objects.filter(user=request.user).values_list("product_id", flat=True)
        )

    return render(request, "shop/product_details.html", {
        "product": product,
        "related_products": related_products,
        "wishlist_product_ids": wishlist_product_ids,
    })


# ===========================
# SIGNUP
# ===========================

def signup(request):
    """Creates a new user account and an empty cart for them."""
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            Cart.objects.create(user=user)
            login(request, user)
            messages.success(request, "Welcome! Your account has been created.")
            return redirect("home")
    else:
        form = SignUpForm()

    return render(request, "shop/signup.html", {"form": form})


# ===========================
# CART
# ===========================

@login_required
def add_to_cart(request, product_id):
    """Adds a product to the logged-in user's cart, respecting stock levels."""
    product = get_object_or_404(Product, id=product_id)

    if product.stock < 1:
        messages.error(request, "This item is out of stock.")
        return redirect("product_detail", id=product.id)

    cart = _get_cart(request.user)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)

    if created:
        messages.success(request, f"{product.name} added to cart.")
    elif item.quantity < product.stock:
        item.quantity += 1
        item.save()
    else:
        messages.error(request, f"Only {product.stock} left in stock.")

    return redirect("view_cart")


@login_required
def view_cart(request):
    cart = _get_cart(request.user)
    return render(request, "shop/cart.html", {"cart": cart})


@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.delete()
    messages.success(request, "Item removed from cart.")
    return redirect("view_cart")


@login_required
def update_cart_quantity(request, item_id):
    """Expects a POST with a 'quantity' field."""
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)

    if request.method == "POST":
        try:
            quantity = int(request.POST.get("quantity", 1))
        except ValueError:
            return redirect("view_cart")

        if quantity > 0:
            item.quantity = min(quantity, item.product.stock)
            item.save()
        else:
            item.delete()

    return redirect("view_cart")


# ===========================
# CHECKOUT
# ===========================

@login_required
def checkout(request):
    cart = _get_cart(request.user)

    if not cart.items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect("view_cart")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                order = form.save(commit=False)
                order.user = request.user
                order.total_amount = cart.total_price
                order.save()

                for item in cart.items.select_related("product"):
                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        quantity=item.quantity,
                        price=item.product.price,
                    )
                    item.product.stock = max(item.product.stock - item.quantity, 0)
                    item.product.save()

                cart.items.all().delete()

            messages.success(request, "Order placed successfully.")
            return redirect("order_success", order_id=order.id)
    else:
        form = CheckoutForm()

    return render(request, "shop/checkout.html", {
        "form": form,
        "cart": cart,
    })


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "shop/order_success.html", {"order": order})


# ===========================
# CONTACT
# ===========================

def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thanks for contacting us!")
            return redirect("contact")
    else:
        form = ContactForm()

    return render(request, "shop/contact.html", {"form": form})


# ===========================
# WISHLIST
# ===========================

@login_required
def toggle_wishlist(request, product_id):
    """Adds the product to the wishlist, or removes it if already there."""
    product = get_object_or_404(Product, id=product_id)
    wishlist_item = Wishlist.objects.filter(user=request.user, product=product)

    if wishlist_item.exists():
        wishlist_item.delete()
        messages.success(request, "Removed from Wishlist.")
    else:
        Wishlist.objects.create(user=request.user, product=product)
        messages.success(request, "Added to Wishlist.")

    return redirect("product_detail", id=product.id)


@login_required
def wishlist(request):
    items = Wishlist.objects.filter(user=request.user).select_related("product")
    return render(request, "shop/wishlist.html", {"items": items})