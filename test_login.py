import requests
import sys

# Create a session to maintain cookies
session = requests.Session()

# Get the login page to retrieve CSRF token
response = session.get('http://127.0.0.1:8000/login-test/')

# Extract CSRF token from the response
csrf_token = None
for line in response.text.split('\n'):
    if 'csrfmiddlewaretoken' in line:
        start = line.find('value="') + 7
        end = line.find('"', start)
        csrf_token = line[start:end]
        break

if not csrf_token:
    print("Could not find CSRF token")
    sys.exit(1)

print(f"Found CSRF token: {csrf_token}")

# Prepare login data
login_data = {
    'username': 'ananthapadmana',
    'password': 'password123',
    'csrfmiddlewaretoken': csrf_token
}

# Set the referer header to match the login page
headers = {
    'Referer': 'http://127.0.0.1:8000/login-test/',
}

# Submit the login form
response = session.post('http://127.0.0.1:8000/login-test/', data=login_data, headers=headers)

print(f"Login response status code: {response.status_code}")

# Check if login was successful by visiting the home page
response = session.get('http://127.0.0.1:8000/')

# Check if 'Logout' appears in the response, indicating we're logged in
if 'Logout' in response.text:
    print("Login successful! Found 'Logout' in the home page.")
else:
    print("Login failed. 'Logout' not found in the home page.")
    
# Print a portion of the response for debugging
print("\nResponse excerpt:")
print(response.text[:500])