from .models import User, OTP
from .utils import send_otp_email
import json
import secrets
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import secrets

def fingerprint_login_begin(request):
    challenge = secrets.token_urlsafe(32)
    request.session['webauthn_challenge'] = challenge
    return JsonResponse({'challenge': challenge})


from django.urls import reverse
from .models import Account, Transaction, Card, OTP
from .forms import AccountCreationForm, TransferForm, CardForm, SignUpForm, ProfileEditForm, AddFundsForm, PasswordChangeCustomForm
from datetime import datetime

def home(request):
    """Home page view"""
    return render(request, 'banking/home.html')

def register_fingerprint(request):
    """View for fingerprint registration"""
    if request.method == 'POST':
        try:
            fingerprint_data = json.loads(request.body).get('fingerprint_data')
            if not fingerprint_data:
                return JsonResponse({'success': False, 'error': 'No fingerprint data provided'})
            
            if not request.user.is_authenticated:
                return JsonResponse({'success': False, 'error': 'User not authenticated'})
            
            # Store fingerprint data (in production, this should be encrypted)
            request.user.fingerprint_template = fingerprint_data
            request.user.fingerprint_enabled = True
            request.user.fingerprint_registered_at = datetime.now()
            request.user.save()
            
            return JsonResponse({'success': True, 'message': 'Fingerprint registered successfully'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return render(request, 'banking/register_fingerprint.html')

def check_fingerprint_status(request, username):
    """Check if fingerprint authentication is available for a user"""
    try:
        user = User.objects.get(username=username)
        return JsonResponse({
            'registered': user.fingerprint_enabled and bool(user.fingerprint_template),
            'enabled': user.fingerprint_enabled
        })
    except User.DoesNotExist:
        return JsonResponse({'registered': False, 'enabled': False})

def fingerprint_login(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            assertion = data.get('assertion')
            challenge = request.session.pop('webauthn_challenge', None)

            if not all([assertion, challenge]):
                return JsonResponse({'success': False, 'error': 'Missing assertion or challenge'}, status=400)

            # For demonstration, we're not fully verifying the assertion here.
            # In a real application, you would use a library like `webauthn` to
            # verify the assertion against the stored public key.

            # Assuming verification is successful, log the user in.
            # You would typically find the user associated with the credential ID.
            # For now, we'll just return a success message.

            return JsonResponse({'success': True, 'redirect_url': reverse('home')})

        except (json.JSONDecodeError, KeyError) as e:
            return JsonResponse({'success': False, 'error': f'Invalid request: {e}'}, status=400)

    return JsonResponse({'success': False, 'error': 'Invalid request method'}, status=405)

# User Authentication Views
def user_login(request):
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
                    # Generate and send OTP
                    otp_code = secrets.token_hex(3)  # 6-digit hex
                    otp = OTP.objects.create(user=user, otp_code=otp_code)
                    send_otp_email(user, otp)
                    
                    # Store user's pk in session to log them in after OTP verification
                    request.session['user_pk_for_otp'] = user.pk
                    
                    return JsonResponse({
                        'success': True, 
                        'message': 'OTP sent to your email.',
                        'redirect_url': reverse('verify_otp')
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
            # Generate and send OTP
            otp_code = secrets.token_hex(3)
            otp = OTP.objects.create(user=user, otp_code=otp_code)
            send_otp_email(user, otp)
            
            # Store user's pk in session to log them in after OTP verification
            request.session['user_pk_for_otp'] = user.pk
            
            return redirect('verify_otp')
            
    return render(request, 'banking/login.html')

def verify_otp(request):
    if request.method == 'POST':
        otp_code = request.POST.get('otp_code')
        user_pk = request.session.get('user_pk_for_otp')

        if not otp_code or not user_pk:
            return render(request, 'banking/verify_otp.html', {'error': 'Invalid request'})

        try:
            user = User.objects.get(pk=user_pk)
            # Remove is_used filter since the field was removed from the model
            otp = OTP.objects.get(user=user, otp_code=otp_code)

            if otp.is_valid():
                # Delete the OTP after successful verification instead of marking as used
                otp.delete()
                login(request, user, backend="django.contrib.auth.backends.ModelBackend")
                del request.session['user_pk_for_otp']
                return redirect('home')
            else:
                return render(request, 'banking/verify_otp.html', {'error': 'Invalid or expired OTP'})
        except (User.DoesNotExist, OTP.DoesNotExist):
            return render(request, 'banking/verify_otp.html', {'error': 'Invalid OTP'})
            
    return render(request, 'banking/verify_otp.html')

@login_required
def user_logout(request):
    """Custom logout view"""
    from django.contrib.auth import logout
    logout(request)
    return redirect('home')

# Bank Account Views
@login_required
def account_list(request):
    """List all bank accounts for the logged-in user"""
    accounts = Account.objects.filter(user=request.user)
    return render(request, 'banking/account_list.html', {'accounts': accounts})

@login_required
def account_detail(request, account_id):
    """Display details of a specific bank account"""
    account = get_object_or_404(Account, id=account_id, user=request.user)
    recent_transactions = Transaction.objects.filter(
        account=account
    ).order_by('-date')[:10]
    return render(request, 'banking/account_detail.html', {
        'account': account,
        'recent_transactions': recent_transactions
    })

@login_required
def create_account(request):
    """Create a new bank account"""
    if request.method == 'POST':
        form = AccountCreationForm(request.POST)
        if form.is_valid():
            account = form.save(commit=False)
            account.user = request.user
            account.save()
            return redirect('account_list')
    else:
        form = AccountCreationForm()
    return render(request, 'banking/create_account.html', {'form': form})

# Transaction Views
@login_required
def transaction_list(request):
    """List all transactions for the logged-in user"""
    transactions = Transaction.objects.filter(
        account__user=request.user
    ).order_by('-date')
    return render(request, 'banking/transaction_list.html', {'transactions': transactions})

@login_required
def create_transaction(request):
    """Create a new transaction"""
    if request.method == 'POST':
        form = TransferForm(request.POST)
        form.fields['account'].queryset = Account.objects.filter(user=request.user)
        if form.is_valid():
            transaction = form.save(commit=False)
            # Update account balance
            if transaction.transaction_type == 'debit':
                transaction.account.balance -= transaction.amount
            else:
                transaction.account.balance += transaction.amount
            transaction.account.save()
            transaction.save()
            return redirect('transaction_list')
    else:
        form = TransferForm()
        form.fields['account'].queryset = Account.objects.filter(user=request.user)
    return render(request, 'banking/create_transaction.html', {'form': form})

# Card Views
@login_required
def card_list(request):
    """List all cards for the logged-in user"""
    cards = Card.objects.filter(account__user=request.user)
    return render(request, 'banking/cards_list.html', {'cards': cards})

@login_required
def create_card(request):
    """Create a new card"""
    if request.method == 'POST':
        form = CardForm(request.POST)
        if form.is_valid():
            card = form.save(commit=False)
            card.user = request.user
            card.save()
            return redirect('card_list')
    else:
        form = CardForm()
    return render(request, 'banking/create_card.html', {'form': form})

# OTP Views
@login_required
def budget_list(request):
    """List all budgets for the logged-in user"""
    budgets = OTP.objects.filter(user=request.user)
    return render(request, 'banking/budget_list.html', {'budgets': budgets})

@login_required
def create_budget(request):
    """Create a new budget"""
    if request.method == 'POST':
        form = OTPForm(request.POST)
        if form.is_valid():
            budget = form.save(commit=False)
            budget.user = request.user
            budget.save()
            return redirect('budget_list')
    else:
        form = OTPForm()
    return render(request, 'banking/create_budget.html', {'form': form})

# OTP Views
@login_required
def loan_list(request):
    """List all loans for the logged-in user"""
    loans = OTP.objects.filter(user=request.user)
    return render(request, 'banking/loan_list.html', {'loans': loans})

@login_required
def create_loan(request):
    """Create a new loan"""
    if request.method == 'POST':
        form = OTPForm(request.POST)
        if form.is_valid():
            loan = form.save(commit=False)
            loan.user = request.user
            loan.save()
            return redirect('loan_list')
    else:
        form = OTPForm()
    return render(request, 'banking/create_loan.html', {'form': form})

# Dashboard View
@login_required
def dashboard(request):
    """User dashboard with account summary"""
    accounts = Account.objects.filter(user=request.user)
    total_balance = sum(account.balance for account in accounts)
    recent_transactions = Transaction.objects.filter(
        account__user=request.user
    ).order_by('-date')[:5]
    
    context = {
        'accounts': accounts,
        'total_balance': total_balance,
        'recent_transactions': recent_transactions,
    }
    return render(request, 'banking/dashboard.html', context)

# Missing view functions
def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        account_form = AccountCreationForm(request.POST)
        if form.is_valid() and account_form.is_valid():
            user = form.save()
            account = account_form.save(commit=False)
            account.user = user
            account.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect('home')
    else:
        form = SignUpForm()
        account_form = AccountCreationForm()
    return render(request, 'banking/signup.html', {'form': form, 'account_form': account_form})

def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def edit_profile(request):
    if request.method == 'POST':
        if 'change_password' in request.POST:
            # Handle password change
            password_form = PasswordChangeCustomForm(user=request.user, data=request.POST)
            if password_form.is_valid():
                password_form.save()
                return JsonResponse({'success': True, 'message': 'Password changed successfully'})
            return JsonResponse({'success': False, 'errors': password_form.errors})
        else:
            # Handle profile edit
            form = ProfileEditForm(request.POST, instance=request.user)
            if form.is_valid():
                form.save()
                return JsonResponse({'success': True, 'message': 'Profile updated successfully'})
            return JsonResponse({'success': False, 'errors': form.errors})
    else:
        # Handle GET request - display both profile and password forms
        form = ProfileEditForm(instance=request.user)
        password_form = PasswordChangeCustomForm(user=request.user)
        return render(request, 'banking/edit_profile.html', {
            'form': form,
            'password_form': password_form
        })

def saved_cards(request):
    cards = Card.objects.filter(account__user=request.user)
    return render(request, 'banking/saved_cards.html', {'cards': cards})

def add_card(request):
    if request.method == 'POST':
        form = CardForm(request.POST)
        if form.is_valid():
            card = form.save(commit=False)
            card.account = request.user.account
            card.save()
            
            # Add 1000 rupees to account balance when new card is created
            account = request.user.account
            account.balance += 1000
            account.save()
            
            return redirect('saved_cards')
    else:
        form = CardForm()
    return render(request, 'banking/add_card.html', {'form': form})

def add_funds(request):
    if request.method == 'POST':
        form = AddFundsForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            # Add funds logic here
            return JsonResponse({'success': True})
        return JsonResponse({'success': False, 'errors': form.errors})
    else:
        # Handle GET request - display both profile and password forms
        form = ProfileEditForm(instance=request.user)
        password_form = PasswordChangeCustomForm(user=request.user)
        return render(request, 'banking/edit_profile.html', {
            'form': form,
            'password_form': password_form
        })

@csrf_exempt
def delete_card(request, card_id):
    if request.method == 'POST':
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Authentication required'}, status=401)
        
        try:
            card = Card.objects.get(id=card_id, account__user=request.user)
            card.delete()
            return JsonResponse({'success': True, 'message': 'Card deleted successfully'})
        except Card.DoesNotExist:
            return JsonResponse({'error': 'Card not found'}, status=404)
    elif request.method == 'DELETE':
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Authentication required'}, status=401)
            
        try:
            card = Card.objects.get(id=card_id, account__user=request.user)
            card.delete()
            return JsonResponse({'success': True})
        except Card.DoesNotExist:
            return JsonResponse({'error': 'Card not found'}, status=404)
    return JsonResponse({'error': 'Method not allowed'}, status=405)

@login_required
def transfer_funds(request):
    if request.method == 'POST':
        user_account = request.user.account
        form = TransferForm(request.POST, user_account=user_account)
        if form.is_valid():
            # Transfer logic here - create the transaction
            recipient_account = form.cleaned_data['recipient_account_number']  # This is now an Account object
            amount = form.cleaned_data['amount']
            description = form.cleaned_data.get('description', '')
            
            # Prevent self-transfer
            if recipient_account == user_account:
                form.add_error('recipient_account_number', 'You cannot transfer to your own account.')
                return render(request, 'banking/transfer.html', {'form': form})

            # Ensure sufficient balance
            if amount > user_account.balance:
                form.add_error('amount', 'Insufficient balance for this transfer.')
                return render(request, 'banking/transfer.html', {'form': form})

            # Create transaction and update balances atomically
            with db_transaction.atomic():
                transaction = Transaction.objects.create(
                    sender=user_account,
                    recipient=recipient_account,
                    amount=amount,
                    description=description,
                    status='COMPLETED'
                )

                user_account.balance -= amount
                user_account.save()

                recipient_account.balance += amount
                recipient_account.save()
            
            # Redirect to transaction history after successful transfer
            return redirect('transactions')
        else:
            # If form is invalid, show errors on the same page
            return render(request, 'banking/transfer.html', {'form': form})
    else:
        # Handle GET request - display transfer form
        user_account = request.user.account
        form = TransferForm(user_account=user_account)
        return render(request, 'banking/transfer.html', {'form': form})

def login_test(request):
    return JsonResponse({'message': 'Login test endpoint'})

def budget_planner(request):
    return render(request, 'budget/budget_planner.html')

def savings_calculator(request):
    return render(request, 'savings_calculator.html')

def demo_cards_and_transactions(request):
    # Demo data for cards and transactions
    return JsonResponse({'demo': 'data'})

from django.db.models import Q
from django.db import transaction as db_transaction
@login_required
def transactions(request):
    if request.method == 'GET':
        # Correctly filter transactions for the logged-in user
        transactions = Transaction.objects.filter(
            Q(sender__user=request.user) | Q(recipient__user=request.user)
        ).order_by('-timestamp').distinct()
        return render(request, 'banking/transactions.html', {'transactions': transactions})
    
    # Handle other methods if necessary, or return method not allowed
    else:
        # Handle GET request - display both profile and password forms
        form = ProfileEditForm(instance=request.user)
        password_form = PasswordChangeCustomForm(user=request.user)
        return render(request, 'banking/edit_profile.html', {
            'form': form,
            'password_form': password_form
        })

@login_required
def profile_view(request):
    # Get the user account data
    try:
        account = request.user.account
    except Account.DoesNotExist:
        account = None
    
    return render(request, 'banking/profile.html', {'user': request.user, 'account': account})

def test_webauthn(request):
    """WebAuthn compatibility test page"""
    return render(request, "test_webauthn.html")


def fingerprint_login_page(request):
    """Fingerprint login page with username input and fingerprint scanning"""
    return render(request, "registration/fingerprint_login.html")

def fingerprint_register_page(request):
    """Fingerprint registration page with username input and double scanning"""
    return render(request, "registration/fingerprint_register.html")
