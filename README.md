# Om Jewellery — Full-Stack E-Commerce Web Application

A complete e-commerce platform built with Django and PostgreSQL, featuring user authentication, a stock-aware shopping cart, atomic checkout processing, wishlist, product search, and a fully managed admin backend.

![Python](https://img.shields.io/badge/Python-3.x-blue)
![Django](https://img.shields.io/badge/Django-6.0.6-green)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-336791)

---

## Overview

Om Jewellery is a server-rendered Django application simulating a real jewellery storefront — from product browsing through to order placement. It was built to practice core backend engineering concepts: relational schema design, transactional data integrity, authentication, and form validation, alongside a clean, custom-styled frontend.

## Features

**Storefront**
- Dynamic homepage and category-filtered product collections, pulled live from PostgreSQL
- Product detail pages with related-product recommendations
- Product search by name
- Responsive, dark-themed UI with a consistent gold accent color (Tailwind CSS + Google Fonts)

**Accounts**
- Custom signup form (extends Django's `UserCreationForm` with a required email field)
- Login / logout with `next=` redirect support (returns users to the page they came from after logging in)
- Each new user automatically receives their own cart on signup

**Shopping Cart**
- Add to cart, update quantity, and remove items
- Stock-aware: quantity is clamped server-side to available inventory, preventing overselling
- Cart access is protected — users can only view/modify their own cart items (enforced via ownership checks, not just UI hiding)

**Checkout**
- Full checkout flow: shipping details form → order creation → stock deduction → cart clearing
- Wrapped in a database transaction (`transaction.atomic()`) — if any step fails, the entire operation rolls back, so an order is never left in a half-created state
- Order confirmation page showing order ID and total

**Wishlist**
- Toggle-based add/remove wishlist per user
- Dedicated wishlist page

**Contact**
- Contact form backed by a real database model, viewable in Django admin

**Admin**
- Custom Django admin configuration for Category, Product, Cart, Order, Contact, and Wishlist
- Inline order items visible directly inside each Order in admin
- Editable price/stock/status fields directly from admin list views

**Testing**
- Unit tests covering cart stock limits, login requirements, and checkout order/stock integrity (`python manage.py test`)

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Django 6.0.6 |
| Database | PostgreSQL |
| Frontend | Django Templates, Tailwind CSS (CDN), Google Fonts |
| Auth | Django's built-in `django.contrib.auth` |
| Config | `python-decouple` for environment-based settings |

## Project Structure

jewellery1/
├── jewellery_shop/          # Project configuration
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py / asgi.py
├── shop/                    # Main application
│   ├── models.py            # Category, Product, Cart, CartItem, Order, OrderItem, Contact, Wishlist
│   ├── views.py
│   ├── forms.py             # SignUpForm, CheckoutForm, ContactForm
│   ├── urls.py
│   ├── admin.py
│   ├── tests.py
│   └── templates/shop/      # All HTML templates
├── media/                   # Uploaded product/category images
├── .env                     # Local secrets (not committed)
├── .gitignore
├── requirements.txt
└── manage.py




## Data Model

- **Category** → **Product** (one-to-many)
- **Cart** (one-to-one with User) → **CartItem** → **Product**
- **Order** (linked to User) → **OrderItem** (price snapshot at time of purchase) → **Product**
- **Wishlist** (User + Product, unique together)
- **Contact** (standalone inquiry log)

## Key Implementation Details

- **Atomic checkout** — order creation, order-item generation, stock decrement, and cart clearing are wrapped in a single database transaction to guarantee consistency.
- **Authorization on cart operations** — `remove_from_cart` and `update_cart_quantity` filter by `cart__user=request.user`, preventing a logged-in user from manipulating another user's cart by guessing item IDs.
- **`select_related()`** used on product/category queries to reduce database round-trips.
- **Environment-based configuration** — `SECRET_KEY` and database credentials are loaded via `python-decouple` from a local `.env` file, never hardcoded.

## Setup Instructions

1. **Clone the repository**
```bash
   git clone https://github.com/yourusername/om-jewellery.git
   cd om-jewellery
```

2. **Create and activate a virtual environment**
```bash
   python -m venv venv
   # Windows
   .\venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
```

3. **Install dependencies**
```bash
   pip install -r requirements.txt
```

4. **Create a `.env` file** in the project root:

SECRET_KEY=your-own-secret-key-here
DEBUG=True
DB_NAME=your_db_name
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_HOST=localhost
DB_PORT=5432


5. **Set up PostgreSQL** — create a database matching `DB_NAME` above.

6. **Run migrations**
```bash
   python manage.py migrate
```

7. **Create a superuser** (to access `/admin/`)
```bash
   python manage.py createsuperuser
```

8. **Run the development server**
```bash
   python manage.py runserver
```
   Visit `http://127.0.0.1:8000/`

9. **Run tests**
```bash
   python manage.py test
```

## Screenshots

_Add screenshots here: homepage, product detail, cart, checkout, order confirmation, and Django admin order view._

## Future Improvements

- Django REST Framework API layer for the same data (planned as a separate project)
- Product reviews and ratings
- Coupon/discount codes
- Order history page for logged-in users
- Deployment to a live host (Render/Railway)

## License

This project was built for educational and portfolio purposes.


## 📸 Screenshots

### Homepage
![Homepage](screenshots/homepage.png)

### Collections
![Collections](screenshots/collections.png)

### Product Detail
![Product Detail](screenshots/product-detail.png)

### Cart
![Cart](screenshots/cart.png)

### Checkout
![Checkout](screenshots/checkout.png)

### Order Confirmation
![Order Confirmation](screenshots/order-confirmation.png)

### Wishlist
![Wishlist](screenshots/wishlist.png)

### Login
![Login](screenshots/login.png)

### Sign Up
![Sign Up](screenshots/signup.png)

### Contact
![Contact](screenshots/contact.png)

### Django Admin – Orders List
![Admin Orders List](screenshots/admin-orders-list.png)

### Django Admin – Order Detail
![Admin Order Detail](screenshots/admin-order-detail.png)