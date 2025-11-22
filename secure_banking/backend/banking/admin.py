from django.contrib import admin
from .models import Account, Card, Transaction, OTP

admin.site.register(Account)
admin.site.register(Card)
admin.site.register(Transaction)
admin.site.register(OTP)
