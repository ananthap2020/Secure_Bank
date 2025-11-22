import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'secure_banking.settings')
django.setup()

from django.contrib.auth import get_user_model, authenticate
from django.test.client import RequestFactory

User = get_user_model()

# Create a test request
factory = RequestFactory()
request = factory.get('/')

# Test authentication
user = authenticate(request=request, username='ananthapadmana', password='password123')
print(f"Authentication result: {user}")

# Check if user exists
print(f"User exists: {User.objects.filter(username='ananthapadmana').exists()}")

# Get user and check password
try:
    user_obj = User.objects.get(username='ananthapadmana')
    print(f"User found: {user_obj}")
    print(f"Password check: {user_obj.check_password('password123')}")
except User.DoesNotExist:
    print("User not found")