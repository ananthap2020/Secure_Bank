import re

# Read the original file
with open('banking/views.py', 'r') as f:
    content = f.read()

# Find and replace the user_login function
old_pattern = r'def user_login\(request\):.*?return render\(request, \'banking/login\.html\'\)'
new_function = '''def user_login(request):
    """Custom login view that can handle both regular and fingerprint login"""
    if request.method == 'POST':
        # Handle JSON API requests
        if request.content_type == 'application/json':
            try:
                data = json.loads(request.body)
                username = data.get('username')
                password = data.get('password')
                
                if not username or not password:
                    return JsonResponse({'success': False, 'error': 'Username and password required'})
                
                user = authenticate(request, username=username, password=password)
                if user is not None:
                    login(request, user, backend="django.contrib.auth.backends.ModelBackend")
                    return JsonResponse({
                        'success': True, 
                        'message': 'Login successful',
                        'username': user.username,
                        'redirect_url': '/'
                    })
                else:
                    return JsonResponse({'success': False, 'error': 'Invalid credentials'})
            except json.JSONDecodeError:
                return JsonResponse({'success': False, 'error': 'Invalid JSON'})
        
        # Handle form submissions (original behavior)
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user, backend="django.contrib.auth.backends.ModelBackend")
            return redirect('home')
    return render(request, 'banking/login.html')'''

# Replace the function
content = re.sub(old_pattern, new_function, content, flags=re.DOTALL)

# Write the modified content back
with open('banking/views.py', 'w') as f:
    f.write(content)

print("user_login function updated successfully!")
