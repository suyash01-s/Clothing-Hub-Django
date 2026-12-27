# ClothHub (Django)
#Live link: https://suyashs.pythonanywhere.com/
A clothing store built with Python, Django and SQLite, converted from the HTML/CSS ClothHub site.

## Features
- Home, Men, Women, product detail and Contact pages
- Session shopping cart
- Sign up, login, logout and profile with order history
- Checkout: shipping, receipt, demo payment or cash on delivery
- Admin panel (dashboard, orders, products) and Django admin
- Supplier and contact forms saved to the database

## Run it (Python 3.10 or newer)

    python -m venv venv
    venv\Scripts\activate            # Windows
    source venv/bin/activate         # macOS / Linux
    pip install -r requirements.txt
    python manage.py makemigrations store
    python manage.py migrate
    python manage.py seed_products
    python manage.py createsuperuser
    python manage.py test
    python manage.py runserver

## Addresses
| Page | URL |
|---|---|
| Shop | http://127.0.0.1:8000/ |
| Admin panel | http://127.0.0.1:8000/panel/ |
| Django admin | http://127.0.0.1:8000/admin/ |
| Supplier form | http://127.0.0.1:8000/supplier/ |

Log in to both admin areas with the account made by `createsuperuser`.

## Project layout
- `clothinghub/` project settings and root URLs
- `store/` models (database tables), views (page logic), forms, URLs, cart, tests
- `templates/` HTML using Django template language
- `static/` CSS and images

## Notes
Payment is a demonstration only: card and UPI details are never sent to the server.
The default settings are for running on your own computer, not for public hosting.
