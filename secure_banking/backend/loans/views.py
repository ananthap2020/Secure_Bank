from django.shortcuts import render
from decimal import Decimal

def apply_loan(request):
    emi = None
    if request.method == 'POST':
        # Process loan application and calculate EMI
        principal = Decimal(request.POST['principal'])
        annual_rate = Decimal(request.POST['rate'])
        months = int(request.POST['months'])

        r = (annual_rate / Decimal(100)) / 12
        emi = principal * r * (1 + r) ** months / ((1 + r) ** months - 1)
        
    return render(request, 'loan_calculator.html', {'emi': emi})

def emi_calculator(request):
    emi = None
    if request.method == 'POST':
        principal = Decimal(request.POST['principal'])
        annual_rate = Decimal(request.POST['rate'])
        months = int(request.POST['months'])

        r = (annual_rate / Decimal(100)) / 12
        emi = principal * r * (1 + r) ** months / ((1 + r) ** months - 1)

    return render(request, 'loans/emi_calculator.html', {'emi': emi})