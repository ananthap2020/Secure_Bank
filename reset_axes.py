#!/usr/bin/env python
import os
import sys
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'secure_banking.settings')
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'secure_banking/backend'))
django.setup()

# Import axes utilities
from axes.utils import reset

def reset_all_accounts():
    """Reset all locked accounts in Django Axes."""
    print("Resetting all locked accounts...")
    reset()
    print("All accounts have been unlocked!")

def reset_specific_username(username):
    """Reset a specific username in Django Axes."""
    print(f"Resetting account for username: {username}")
    reset(username=username)
    print(f"Account for {username} has been unlocked!")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # If username provided as argument, reset that specific account
        username = sys.argv[1]
        reset_specific_username(username)
    else:
        # Otherwise reset all accounts
        reset_all_accounts()