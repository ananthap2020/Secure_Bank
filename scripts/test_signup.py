import requests
from bs4 import BeautifulSoup

s = requests.Session()
base = 'http://127.0.0.1:8000'
# fetch signup page
r = s.get(base + '/signup/')
print('GET /signup/ status', r.status_code)
# parse CSRF token
soup = BeautifulSoup(r.text, 'html.parser')
csrf = soup.find('input', {'name': 'csrfmiddlewaretoken'})
if csrf:
    token = csrf['value']
    print('CSRF token found')
else:
    print('No csrf token')
    token = ''

payload = {
    'username': 'testuser1',
    'email': 'test1@example.com',
    'password1': 'strongpassword123',
    'password2': 'strongpassword123',
    'csrfmiddlewaretoken': token,
}
headers = {'Referer': base + '/signup/'}
post = s.post(base + '/signup/', data=payload, headers=headers, allow_redirects=False)
print('POST /signup/ status', post.status_code)
print('Location:', post.headers.get('Location'))
print(post.text[:500])
