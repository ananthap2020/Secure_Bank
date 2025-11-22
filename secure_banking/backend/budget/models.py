from django.db import models
from django.conf import settings

class Budget(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    category = models.CharField(max_length=100)  # e.g. Food, Rent, Transport
    limit = models.DecimalField(max_digits=10, decimal_places=2)  # planned budget
    spent = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # actual spent
    month = models.DateField()  # which month this budget applies to

    def remaining(self):
        return self.limit - self.spent

    def __str__(self):
        return f"{self.user.username} - {self.category} ({self.month})"
