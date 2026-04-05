from django.core.management.base import BaseCommand
from users.models import User


class Command(BaseCommand):
    help = "Создаёт администратора-суперпользователя с предопределёнными данными."

    def handle(self, *args, **options):
        email = "admin@example.com"
        password = "1234admin"

        if User.objects.filter(email=email).exists():
            self.stdout.write(self.style.WARNING("Администратор уже существует"))
            return

        User.objects.create_superuser(
            email=email,
            password=password
        )

        self.stdout.write(
            self.style.SUCCESS(f"Successfully created admin with email {email}")
        )
