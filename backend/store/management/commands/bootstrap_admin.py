import os
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

class Command(BaseCommand):
    help = "Create a local development superuser if it does not already exist."
    def handle(self, *args, **options):
        User = get_user_model()
        username = os.getenv("DJANGO_SUPERUSER_USERNAME", "admin")
        password = os.getenv("DJANGO_SUPERUSER_PASSWORD", "ShopZoneAdmin123!")
        email = os.getenv("DJANGO_SUPERUSER_EMAIL", "admin@shopzone.local")
        if not User.objects.filter(username=username).exists():
            User.objects.create_superuser(username=username, email=email, password=password)
            self.stdout.write(self.style.SUCCESS(f"Created development admin: {username}"))
        else:
            self.stdout.write("Development admin already exists.")
