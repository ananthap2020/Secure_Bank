import requests
import re
from bs4 import BeautifulSoup

# Base URL
base_url = 'http://127.0.0.1:8000'

# Create a session to maintain cookies
session = requests.Session()

# First, get the CSRF token from the login page
login_page = session.get(f'{base_url}/login-test/')
soup = BeautifulSoup(login_page.text, 'html.parser')
csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})['value']
print(f'Found CSRF token: {csrf_token}')

# Login with the test user
login_data = {
    'csrfmiddlewaretoken': csrf_token,
    'username': 'ananthapadmana',
    'password': 'password123'
}

login_response = session.post(
    f'{base_url}/login-test/',
    data=login_data,
    headers={'Referer': f'{base_url}/login-test/'}
)

print(f'Login response status code: {login_response.status_code}')

# Check if login was successful by looking for 'Logout' on the home page
home_page = session.get(f'{base_url}/')
if 'Logout' in home_page.text:
    print('Login successful! Found \'Logout\' in the home page.')
    
    # Now test logout functionality
    logout_response = session.get(f'{base_url}/logout/')
    print(f'Logout response status code: {logout_response.status_code}')
    
    # Check if logout was successful by looking at the home page again
    home_page_after_logout = session.get(f'{base_url}/')
    if 'Log in' in home_page_after_logout.text and 'Logout' not in home_page_after_logout.text:
        print('Logout successful! Found \'Log in\' and no \'Logout\' in the home page after logout.')
    else:
        print('Logout failed! Still logged in or page structure unexpected.')
        
    # Print a small excerpt of the response for verification
    print('\nResponse excerpt after logout:')
    print(home_page_after_logout.text[:500])
else:
    print('Login failed! Could not find \'Logout\' in the home page.')