from django.urls import path
from . import views

urlpatterns = [
    path('apply/', views.apply_loan, name='apply_loan'),
    path('emi-calculator/', views.emi_calculator, name='emi_calculator'),
]