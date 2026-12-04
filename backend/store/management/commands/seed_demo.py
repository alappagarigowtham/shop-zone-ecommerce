from decimal import Decimal
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from store.models import Category, Product

class Command(BaseCommand):
    help = "Create demo categories, products and a demo customer."
    def handle(self, *args, **options):
        User = get_user_model()
        User.objects.get_or_create(username="customer", defaults={"email": "customer@shopzone.local"})
        customer = User.objects.get(username="customer")
        if not customer.has_usable_password():
            customer.set_password("ShopZone123!")
            customer.save()
        catalog = {
            "Electronics": [
                ("Wireless Headphones", "Noise-isolating over-ear headphones.", "2499.00", 30),
                ("Smart Watch", "Fitness and notification smartwatch.", "3999.00", 20),
                ("Bluetooth Speaker", "Portable wireless speaker.", "1799.00", 25),
            ],
            "Fashion": [
                ("Classic Cotton T-Shirt", "Everyday cotton crew-neck T-shirt.", "599.00", 50),
                ("Running Shoes", "Lightweight everyday running shoes.", "2299.00", 18),
                ("Urban Backpack", "Water-resistant everyday backpack.", "1499.00", 22),
            ],
            "Home": [
                ("Desk Lamp", "Adjustable LED desk lamp.", "899.00", 15),
                ("Insulated Bottle", "Reusable stainless steel bottle.", "499.00", 40),
                ("Coffee Maker", "Compact filter coffee maker.", "2799.00", 10),
            ],
        }
        for cat_name, products in catalog.items():
            category, _ = Category.objects.get_or_create(name=cat_name, defaults={"slug": slugify(cat_name)})
            for name, desc, price, stock in products:
                Product.objects.get_or_create(
                    slug=slugify(name),
                    defaults={"category": category, "name": name, "description": desc,
                              "price": Decimal(price), "stock": stock,
                              "image_url": ""}
                )
        self.stdout.write(self.style.SUCCESS("Demo catalogue and customer are ready."))
