import uuid
from decimal import Decimal
from django.conf import settings
from django.db import models
from django.contrib.auth.models import AbstractUser

# Function to generate default account number
def generate_account_number():
    return str(uuid.uuid4().int)[:12]  # 12-digit unique number

class User(AbstractUser):
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    is_email_verified = models.BooleanField(default=False)

class Account(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    account_number = models.CharField(
        max_length=20,
        unique=True,
        default=generate_account_number  # ✅ No lambda, uses function
    )
    balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00')
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.account_number}"

class Transaction(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]
    reference = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    sender = models.ForeignKey(Account, related_name='sent_transactions', on_delete=models.CASCADE)
    recipient = models.ForeignKey(Account, related_name='received_transactions', on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    timestamp = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.reference} - {self.status}"


class Card(models.Model):
    CARD_TYPE_CHOICES = [
        ('VISA', 'Visa'),
        ('MC', 'MasterCard'),
        ('AMEX', 'Amex'),
        ('DISC', 'Discover'),
    ]
    account = models.ForeignKey(Account, related_name='cards', on_delete=models.CASCADE)
    cardholder_name = models.CharField(max_length=100)
    card_number = models.CharField(max_length=19)
    card_type = models.CharField(max_length=10, choices=CARD_TYPE_CHOICES, blank=True)
    expiry_month = models.PositiveSmallIntegerField()
    expiry_year = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def last4(self):
        return self.card_number[-4:]

    def __str__(self):
        return f"{self.cardholder_name} ****{self.last4()}"