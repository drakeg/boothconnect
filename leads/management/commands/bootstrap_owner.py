import getpass

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Create the first Django owner account; refuses to replace an existing account."

    def add_arguments(self, parser):
        parser.add_argument("email")
        parser.add_argument("--password")

    def handle(self, *args, **options):
        user_model = get_user_model()
        email = options["email"].strip().lower()
        if user_model.objects.exists():
            raise CommandError("Owner setup has already been completed; no account was changed.")
        password = options["password"] or getpass.getpass("Owner password (hidden): ")
        if len(password) < 12:
            raise CommandError("Owner password must be at least 12 characters.")
        user_model.objects.create_superuser(username=email, email=email, password=password)
        self.stdout.write(self.style.SUCCESS("Owner account created."))
