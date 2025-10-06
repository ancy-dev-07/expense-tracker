from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from .forms import SignupForm, LoginForm
from django.contrib.auth.decorators import login_required
from .forms import TransactionForm,BudgetForm
from .models import Transaction,Budget
from django.db.models import Sum

def home(request):
    return render(request, "home.html")


def signup_view(request):
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("login")
    else:
        form = SignupForm()
    return render(request, "registration/signup.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("transaction_list")
    else:
        form = LoginForm()
    return render(request, "registration/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("login")

@login_required
def add_transaction(request):
    if request.method == "POST":
        form = TransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.user = request.user
            transaction.save()
            return redirect("transaction_list")
    else:
        form = TransactionForm()
    return render(request, "add_transaction.html", {"form": form})



@login_required
def transaction_list(request):
    transactions = Transaction.objects.filter(user=request.user).order_by("date")
    total_income = Transaction.total_income(request.user)
    total_expenses = Transaction.total_expense(request.user)
    balance = Transaction.balance(request.user)

    # Category breakdown
    categories = dict(Transaction.CATEGORY_CHOICES)
    category_totals = {}
    total_spent = Transaction.objects.filter(
        user=request.user, transaction_type="expense"
    ).aggregate(total=Sum("amount"))["total"] or 0
    for key, label in categories.items():
        spent = Transaction.objects.filter(
            user=request.user, category=key, transaction_type="expense"
        ).aggregate(total=Sum("amount"))["total"] or 0
        percent = round((spent / total_spent * 100), 2) if total_spent > 0 else 0
        category_totals[label] = percent

    # Budget data per category with overspending flags
    budgets = Budget.objects.filter(user=request.user)
    budget_data = []
    overspent_categories = []  # For optional site-wide alert
    for b in budgets:
        spent = b.spent_amount()
        remaining = b.remaining()
        overspent = b.overspent
        spent_percent = (spent / b.amount) * 100 if b.amount > 0 else 0
        overspent_percent = (overspent / b.amount) * 100 if b.amount > 0 else 0
        is_overspent = overspent > 0
        if is_overspent:
            overspent_categories.append(b.get_category_display())
        budget_data.append({
            "category": b.get_category_display(),
            "amount": b.amount,
            "spent_amount": spent,
            "remaining": remaining,
            "overspent": overspent,
            "spent_percent": spent_percent,
            "overspent_percent": overspent_percent,
            "id": b.id,
            "is_overspent": is_overspent,  # <-- Flag for template
        })

    # Prepare chart data
    dates = [t.date.strftime("%Y-%m-%d") for t in transactions]
    incomes = [float(t.amount) if t.transaction_type == "income" else 0 for t in transactions]
    expenses = [float(t.amount) if t.transaction_type == "expense" else 0 for t in transactions]

    return render(request, "transaction_list.html", {
        "transactions": transactions,
        "total_income": total_income,
        "total_expenses": total_expenses,
        "balance": balance,
        "dates": dates,
        "incomes": incomes,
        "expenses": expenses,
        "category_data": category_totals,
        "budget_data": budget_data,
        "overspent_categories": overspent_categories,  # optional site-wide alert
    })

@login_required
def edit_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == "POST":
        form = TransactionForm(request.POST, instance=transaction)
        if form.is_valid():
            form.save()
            return redirect("transaction_list")
    else:
        form = TransactionForm(instance=transaction)
    return render(request, "edit_transaction.html", {"form": form})

@login_required
def delete_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    transaction.delete()
    return redirect("transaction_list")

@login_required
def dashboard(request):
    categories = ['Food', 'Transport', 'Shopping', 'Entertainment', 'Other']
    income_data = []
    expense_data = []

    for cat in categories:
        income = Transaction.objects.filter(
            user=request.user,
            category=cat.lower(),
            transaction_type='income'
        ).aggregate(total=Sum('amount'))['total'] or 0

        expense = Transaction.objects.filter(
            user=request.user,
            category=cat.lower(),
            transaction_type='expense'
        ).aggregate(total=Sum('amount'))['total'] or 0

        income_data.append(float(income))
        expense_data.append(float(expense))

    context = {
        'labels': categories,
        'income_data': income_data,
        'expense_data': expense_data,
    }
    return render(request, "dashboard.html", context)


from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Transaction, TransactionSummary


@receiver([post_save, post_delete], sender=Transaction)
def update_user_summary(sender, instance, **kwargs):
    summary, created = TransactionSummary.objects.get_or_create(user=instance.user)
    summary.update_totals()


def add_budget(request):
    if request.method == 'POST':
        form = BudgetForm(request.POST)
        if form.is_valid():
            budget = form.save(commit=False)  # Don't save yet
            budget.user = request.user        # Assign the logged-in user
            budget.save()                     # Now save
            return redirect('transaction_list')
    else:
        form = BudgetForm()
    return render(request, 'add_budget.html', {'form': form})
def edit_budget(request, pk):
    budget = get_object_or_404(Budget, pk=pk)
    if request.method == "POST":
        form = BudgetForm(request.POST, instance=budget)
        if form.is_valid():
            form.save()
            return redirect("transaction_list")
    else:
        form = BudgetForm(instance=budget)
    return render(request, "edit_budget.html", {"form": form})

def delete_budget(request, pk):
    budget = get_object_or_404(Budget, pk=pk)
    if request.method == "POST":
        budget.delete()
        return redirect("transaction_list")
    return render(request, "confirm_delete_budget.html", {"budget": budget})