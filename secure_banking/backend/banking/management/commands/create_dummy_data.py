# banking/management/commands/create_dummy_data.py
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from banking.models import Account, Card, Transaction
from decimal import Decimal
from django.utils import timezone
import random

User = get_user_model()

class Command(BaseCommand):
    help = "Create dummy users, accounts, cards and transactions for demo/testing"

    def handle(self, *args, **options):
        # Create a demo user
        username = "demo_user"
        email = "demo@example.com"
        password = "demo12345"

        user, created = User.objects.get_or_create(username=username, defaults={"email": email})
        if created:
            user.set_password(password)
            user.save()
            self.stdout.write(self.style.SUCCESS(f"Created user {username} / password: {password}"))
        else:
            self.stdout.write(self.style.WARNING(f"User {username} already exists"))

        # Ensure account exists
        account, _ = Account.objects.get_or_create(user=user)
        self.stdout.write(self.style.SUCCESS(f"Using account: {account.account_number}"))

        # Create two demo cards for this account
        def make_card(name, number_suffix):
            number = f"4111 1111 1111 {number_suffix:04d}"
            card, created = Card.objects.get_or_create(
                account=account,
                card_number=number,
                defaults={
                    "cardholder_name": name,
                    "card_type": "VISA" if number.startswith("4") else "MC",
                    "expiry_month": random.randint(1, 12),
                    "expiry_year": timezone.now().year + random.randint(1, 5),
                },
            )
            return card

        card1 = make_card("Demo User", 1111)
        card2 = make_card("Demo User", 2222)
        self.stdout.write(self.style.SUCCESS(f"Created/used cards: {card1.card_number}, {card2.card_number}"))

        # Create some demo transactions between the account and a fictitious recipient account
        # Create a recipient account (different user)
        recip_user, _ = User.objects.get_or_create(username="recipient", defaults={"email": "recipient@example.com"})
        recip_acc, _ = Account.objects.get_or_create(user=recip_user)

        statuses = ["COMPLETED", "PENDING", "FAILED"]
        for i in range(8):
            amount = Decimal(random.randint(100, 5000)) / Decimal(100)  # e.g., 1.00 to 50.00
            t = Transaction.objects.create(
                sender=account,
                recipient=recip_acc,
                amount=amount,
                status=random.choice(statuses),
                description=f"Demo payment #{i+1}",
            )
            self.stdout.write(self.style.SUCCESS(f"Created transaction {t.reference} amount {amount} status {t.status}"))

        self.stdout.write(self.style.SUCCESS("Dummy data creation complete."))
