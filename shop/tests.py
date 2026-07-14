from django.test import TestCase
from django.contrib.auth.models import User
from .models import Category, Product, Cart, CartItem, Order


class CartTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpass123")
        Cart.objects.create(user=self.user)
        self.category = Category.objects.create(name="Rings")
        self.product = Product.objects.create(
            category=self.category,
            name="Test Ring",
            description="A test ring",
            price=100,
            stock=2
        )

    def test_add_to_cart_creates_item(self):
        self.client.login(username="testuser", password="testpass123")
        self.client.post(f"/cart/add/{self.product.id}/")

        cart = Cart.objects.get(user=self.user)
        self.assertEqual(cart.items.count(), 1)
        self.assertEqual(cart.items.first().quantity, 1)

    def test_add_to_cart_respects_stock_limit(self):
        self.client.login(username="testuser", password="testpass123")
        # product has stock=2, try adding 3 times
        self.client.post(f"/cart/add/{self.product.id}/")
        self.client.post(f"/cart/add/{self.product.id}/")
        self.client.post(f"/cart/add/{self.product.id}/")

        cart = Cart.objects.get(user=self.user)
        item = cart.items.first()
        self.assertEqual(item.quantity, 2)  # should be clamped at stock limit, not 3

    def test_add_to_cart_requires_login(self):
        response = self.client.post(f"/cart/add/{self.product.id}/")
        self.assertEqual(response.status_code, 302)  # redirected to login, not allowed through

    def test_remove_from_cart(self):
        self.client.login(username="testuser", password="testpass123")
        self.client.post(f"/cart/add/{self.product.id}/")
        cart = Cart.objects.get(user=self.user)
        item = cart.items.first()

        self.client.get(f"/cart/remove/{item.id}/")
        self.assertEqual(cart.items.count(), 0)


class CheckoutTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="buyer", password="testpass123")
        Cart.objects.create(user=self.user)
        self.category = Category.objects.create(name="Necklaces")
        self.product = Product.objects.create(
            category=self.category,
            name="Test Necklace",
            description="A test necklace",
            price=250,
            stock=5
        )
        self.client.login(username="buyer", password="testpass123")
        self.client.post(f"/cart/add/{self.product.id}/")

    def test_checkout_creates_order_and_clears_cart(self):
        response = self.client.post("/checkout/", {
            "full_name": "Test Buyer",
            "phone": "9876543210",
            "address": "123 Test Street",
            "city": "Test City",
            "state": "Test State",
            "pincode": "440001",
        })

        # order should now exist
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        self.assertEqual(order.user, self.user)
        self.assertEqual(order.items.count(), 1)

        # cart should be empty after checkout
        cart = Cart.objects.get(user=self.user)
        self.assertEqual(cart.items.count(), 0)

    def test_checkout_decreases_stock(self):
        self.client.post("/checkout/", {
            "full_name": "Test Buyer",
            "phone": "9876543210",
            "address": "123 Test Street",
            "city": "Test City",
            "state": "Test State",
            "pincode": "440001",
        })

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 4)  # started at 5, bought 1