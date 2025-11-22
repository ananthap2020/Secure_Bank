from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.views.decorators.csrf import csrf_exempt
from . import views
from .forms import CustomSetPasswordForm

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', csrf_exempt(views.user_login), name='login'),
    path('verify-otp/', csrf_exempt(views.verify_otp), name='verify_otp'),
    path('signup/', csrf_exempt(views.signup), name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/edit/', csrf_exempt(views.edit_profile), name='edit_profile'),
    path('cards/', csrf_exempt(views.card_list), name='cards_list'),
    path('cards/saved/', csrf_exempt(views.saved_cards), name='saved_cards'),
    path('cards/add/', csrf_exempt(views.add_card), name='add_card'),
    path('cards/add-funds/', csrf_exempt(views.add_funds), name='add_funds'),
    path('cards/delete/<int:card_id>/', views.delete_card, name='delete_card'),
    path('login-test/', csrf_exempt(views.login_test), name='login_test'),
    path("budget/", include("budget.urls")),
    path('budget-planner/', views.budget_planner, name='budget_planner'),
    path('savings-calculator/', views.savings_calculator, name='savings_calculator'),
    path('demo-data/', views.demo_cards_and_transactions, name='demo_cards'),
    path('transfer/', views.transfer_funds, name='transfer'),
    path('transactions/', views.transactions, name='transactions'),
    path('account/create/', views.create_account, name='create_account'),
    path('profile/', views.profile_view, name='profile'),
    # Removed duplicate admin URL
    # Password reset routes
    path('password_reset/', auth_views.PasswordResetView.as_view(
        template_name='banking/password_reset.html'
    ), name='password_reset'),
    path('password_reset_done/', auth_views.PasswordResetDoneView.as_view(
        template_name='banking/password_reset_done.html'
    ), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='banking/password_reset_confirm.html',
        form_class=CustomSetPasswordForm
    ), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(
        template_name='banking/password_reset_complete.html'
    ), name='password_reset_complete'),
    # Fingerprint authentication URLs
    path("fingerprint/register/", csrf_exempt(views.register_fingerprint), name="register_fingerprint"),
    path("fingerprint/login/begin/", views.fingerprint_login_page, name="fingerprint_login_begin"),
    path("fingerprint/login/", csrf_exempt(views.fingerprint_login), name="fingerprint_login"),
    path("fingerprint/check/<str:username>/", views.check_fingerprint_status, name="check_fingerprint_status"),
    # WebAuthn compatibility test page
    path("test-webauthn/", views.test_webauthn, name="test_webauthn"),
    # Fingerprint login and registration pages
    path("fingerprint/login/page/", views.fingerprint_login_page, name="fingerprint_login_page"),
    path("fingerprint/register/page/", views.fingerprint_register_page, name="fingerprint_register_page"),
]
