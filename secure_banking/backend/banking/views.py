from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, authenticate
from .forms import SignUpForm
from .forms import CardForm
from .models import Card, Account

def home(request):
    return render(request, "banking/home.html")

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Ensure the user has an Account object
            try:
                # Import here to avoid circular import at module load
                from .models import Account
                Account.objects.get_or_create(user=user)
            except Exception:
                pass
            # Authenticate then log the user in so Django picks the correct backend
            auth_user = authenticate(request, username=user.username, password=form.cleaned_data.get('password1'))
            if auth_user:
                login(request, auth_user)
            messages.success(request, "Account created and signed in.")
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, "banking/signup.html", {'form': form})


def card_list(request):
    if not request.user.is_authenticated:
        return redirect('login')
    try:
        account = request.user.account
    except Account.DoesNotExist:
        account = None
    cards = Card.objects.filter(account=account) if account else []
    return render(request, 'banking/cards_list.html', {'cards': cards})


def add_card(request):
    if not request.user.is_authenticated:
        return redirect('login')
    try:
        account = request.user.account
    except Account.DoesNotExist:
        messages.error(request, 'You need an account before adding a card.')
        return redirect('home')

    if request.method == 'POST':
        form = CardForm(request.POST)
        if form.is_valid():
            card = form.save(commit=False)
            card.account = account
            card.save()
            messages.success(request, 'Card added successfully.')
            return redirect('cards_list')
    else:
        form = CardForm()
    return render(request, 'banking/add_card.html', {'form': form})