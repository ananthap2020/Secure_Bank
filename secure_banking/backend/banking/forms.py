from django import forms
from django.contrib.auth.forms import UserCreationForm, SetPasswordForm, PasswordChangeForm
from django.core.validators import MinValueValidator
from decimal import Decimal
from .models import User, Card, Account

class SignUpForm(UserCreationForm):
    email = forms.EmailField(max_length=254, required=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

class AccountCreationForm(forms.ModelForm):
    confirm_email = forms.EmailField(required=True)
    
    class Meta:
        model = Account
        fields = [
            'full_name', 'date_of_birth', 'gender', 'email', 
            'mobile_number', 'residential_address', 'permanent_address',
            'account_type'
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'residential_address': forms.Textarea(attrs={'rows': 3}),
            'permanent_address': forms.Textarea(attrs={'rows': 3}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        confirm_email = cleaned_data.get('confirm_email')
        
        if email and confirm_email and email != confirm_email:
            raise forms.ValidationError("Email addresses must match.")
        
        return cleaned_data


class CardForm(forms.ModelForm):
    class Meta:
        model = Card
        fields = ['cardholder_name', 'card_number', 'card_type', 'expiry_month', 'expiry_year']
        widgets = {
            'card_number': forms.TextInput(attrs={'placeholder': '1234 5678 9012 3456'}),
        }

class CustomSetPasswordForm(SetPasswordForm):
    """
    Custom form for setting a new password with enhanced validation messages
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['new_password1'].help_text = (
            "Your password must be at least 8 characters long and contain at least "
            "1 uppercase letter, 1 number, and 1 special character."
        )

class TransferForm(forms.Form):
    recipient_account_number = forms.CharField(
        label="Recipient Account Number",
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    amount = forms.DecimalField(
        label="Amount",
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '0.01', 'step': '0.01'})
    )
    description = forms.CharField(
        label="Description",
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    card = forms.ModelChoiceField(
        label="Select Card",
        queryset=None,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    def __init__(self, *args, **kwargs):
        user_account = kwargs.pop('user_account', None)
        super(TransferForm, self).__init__(*args, **kwargs)
        
        if user_account:
            self.fields['card'].queryset = Card.objects.filter(account=user_account)
            
    def clean_recipient_account_number(self):
        account_number = self.cleaned_data.get('recipient_account_number')
        try:
            account = Account.objects.get(account_number=account_number)
            return account  # Return the Account object, not the string
        except Account.DoesNotExist:
            raise forms.ValidationError("This account number does not exist. Please enter a valid account number.")

class AddFundsForm(forms.Form):
    amount = forms.DecimalField(
        label="Amount to Add",
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '0.01', 'step': '0.01'})
    )
    card = forms.ModelChoiceField(
        label="Select Card",
        queryset=None,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    def __init__(self, *args, **kwargs):
        user_account = kwargs.pop('user_account', None)
        super(AddFundsForm, self).__init__(*args, **kwargs)
        
        if user_account:
            self.fields['card'].queryset = Card.objects.filter(account=user_account)

class ProfileEditForm(forms.ModelForm):
    """Form for editing user profile information"""
    email = forms.EmailField(required=True)
    mobile_number = forms.CharField(max_length=15, required=False)
    address_line1 = forms.CharField(max_length=100, required=False, label="Address Line 1")
    address_line2 = forms.CharField(max_length=100, required=False, label="Address Line 2")
    city = forms.CharField(max_length=50, required=False)
    state = forms.CharField(max_length=50, required=False)
    
    class Meta:
        model = Account
        fields = ['email', 'mobile_number']
        
    def save(self, commit=True):
        account = super().save(commit=False)
        account.email = self.cleaned_data['email']
        account.mobile_number = self.cleaned_data['mobile_number']
        account.residential_address = self.cleaned_data['address_line1']
        account.permanent_address = self.cleaned_data['address_line2']
        account.city = self.cleaned_data['city']
        account.state = self.cleaned_data['state']
        
        if commit:
            account.save()
        return account
        
class PasswordChangeCustomForm(PasswordChangeForm):
    """Custom form for changing password"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['new_password1'].help_text = (
            "Your password must be at least 8 characters long and contain at least "
            "1 uppercase letter, 1 number, and 1 special character."
        )
    
    def save(self, commit=True):
        """Save the new password"""
        password = self.cleaned_data["new_password1"]
        self.user.set_password(password)
        if commit:
            self.user.save()
        return self.user