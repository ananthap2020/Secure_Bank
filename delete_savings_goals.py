#!/usr/bin/env python
import os
import sys
import django

# Set up Django environment
sys.path.append(os.path.join(os.path.dirname(__file__), 'secure_banking/backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'secure_banking.settings')
django.setup()

# Import the SavingsGoal model
from savings.models import SavingsGoal
from django.contrib.auth.models import User

def delete_all_savings_goals():
    """Delete all savings goals for all users."""
    goals_count = SavingsGoal.objects.all().count()
    SavingsGoal.objects.all().delete()
    print(f"Deleted {goals_count} savings goals.")

if __name__ == "__main__":
    delete_all_savings_goals()