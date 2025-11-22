from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Budget
from .forms import BudgetForm

@login_required(login_url='/login/')
def budget_list(request):
    budgets = Budget.objects.filter(user=request.user)
    
    # Prepare data for the chart
    labels = [b.category for b in budgets]
    data = [float(b.limit) for b in budgets]  # Using limit instead of amount for the chart
    
    # Get default categories if none exist
    if not budgets.exists():
        default_categories = [
            {"category": "Salary", "limit": 0},
            {"category": "Other Income", "limit": 0},
            {"category": "Housing", "limit": 0},
            {"category": "Utilities", "limit": 0},
            {"category": "Food", "limit": 0},
            {"category": "Transportation", "limit": 0},
            {"category": "Healthcare", "limit": 0},
            {"category": "Entertainment", "limit": 0},
        ]
        context = {
            "budgets": [],
            "default_categories": default_categories,
            "labels": [item["category"] for item in default_categories],
            "data": [item["limit"] for item in default_categories],
            "enable_custom_items": request.session.get('enable_custom_items', False),
            "currency": request.session.get('currency', '$')
        }
    else:
        context = {
            "budgets": budgets,
            "labels": labels,
            "data": data,
            "enable_custom_items": request.session.get('enable_custom_items', False),
            "currency": request.session.get('currency', '$')
        }
    
    return render(request, "budget/budget_list.html", context)

@login_required(login_url='/login/')
def delete_budget(request, budget_id):
    budget = get_object_or_404(Budget, id=budget_id, user=request.user)
    budget.delete()
    return redirect('budget_list')

@login_required(login_url='/login/')
def add_budget(request):
    if request.method == 'POST':
        form = BudgetForm(request.POST)
        if form.is_valid():
            budget = form.save(commit=False)
            budget.user = request.user
            budget.save()
            # Redirect with a flag to indicate a new budget was added
            return redirect('budget_list')
    else:
        form = BudgetForm()
    return render(request, 'budget/add_budget.html', {'form': form})

@login_required(login_url='/login/')
def budget_settings(request):
    enable_custom_items = request.session.get('enable_custom_items', False)
    currency = request.session.get('currency', '$')
    return render(request, 'budget/settings.html', {
        'enable_custom_items': enable_custom_items,
        'currency': currency
    })

@login_required(login_url='/login/')
def toggle_custom_items(request):
    import json
    
    if request.method == 'POST' and request.body:
        data = json.loads(request.body)
        if 'currency' in data:
            request.session['currency'] = data['currency']
            return JsonResponse({'success': True, 'currency': data['currency']})
    
    current_setting = request.session.get('enable_custom_items', False)
    request.session['enable_custom_items'] = not current_setting
    return JsonResponse({'enable_custom_items': not current_setting})
