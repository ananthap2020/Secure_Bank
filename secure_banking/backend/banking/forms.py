from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User
from .models import Card

class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")


class CardForm(forms.ModelForm):
    class Meta:
        model = Card
        fields = ['cardholder_name', 'card_number', 'card_type', 'expiry_month', 'expiry_year']
        widgets = {
            'card_number': forms.TextInput(attrs={'placeholder': '1234 5678 9012 3456'}),
        }