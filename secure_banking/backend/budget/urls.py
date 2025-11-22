from django.urls import path
from . import views

urlpatterns = [
    path("", views.budget_list, name="budget_list"),
    path("add/", views.add_budget, name="add_budget"),
    path("delete/<int:budget_id>/", views.delete_budget, name="delete_budget"),
    path("settings/", views.budget_settings, name="budget_settings"),
    path("toggle_custom_items/", views.toggle_custom_items, name="toggle_custom_items"),
]
