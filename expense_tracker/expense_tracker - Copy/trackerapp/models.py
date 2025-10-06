from django.db import models
from django.contrib.auth.models import User
from django.db.models import Sum
from django.utils import timezone


class Transaction(models.Model):
    TRANSACTION_TYPES = (
        ('income', 'Income'),
        ('expense', 'Expense'),
    )

    CATEGORY_CHOICES = (
        ('Salary', 'Salary'),
        ('Food', 'Food'),
        ('Transport', 'Transport'),
        ('Shopping', 'Shopping'),
        ('Entertainment', 'Entertainment'),
        ('Other', 'Other'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="transactions")
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES,null=True,blank=True)
    date = models.DateField()  # user can select manually
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.transaction_type} - {self.amount} ({self.category})"

    @staticmethod
    def total_income(user):
        return Transaction.objects.filter(user=user, transaction_type="income").aggregate(total=models.Sum("amount"))["total"] or 0

    @staticmethod
    def total_expense(user):
        return Transaction.objects.filter(user=user, transaction_type="expense").aggregate(total=models.Sum("amount"))["total"] or 0

    @staticmethod
    def balance(user):
        return Transaction.total_income(user) - Transaction.total_expense(user)


class TransactionSummary(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="summary")
    total_income = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_expense = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.user.username} - Balance: {self.balance}"

    def update_totals(self):
        income = self.user.transactions.filter(transaction_type="income").aggregate(
            total=Sum("amount")
        )["total"] or 0
        expense = self.user.transactions.filter(transaction_type="expense").aggregate(
            total=Sum("amount")
        )["total"] or 0

        self.total_income = income
        self.total_expense = expense
        self.balance = income - expense
        self.save()

# class Budget(models.Model):
#     PERIOD_CHOICES = (
#         ("monthly", "Monthly"),
#         ("weekly", "Weekly"),
#     )

#     user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="budgets")
#     amount = models.DecimalField(max_digits=10, decimal_places=2)
#     period = models.CharField(max_length=10, choices=PERIOD_CHOICES, default="monthly")
#     start_date = models.DateField(default=timezone.now)

#     def __str__(self):
#         return f"{self.user.username} - {self.period.capitalize()} Budget: {self.amount}"

#     def spent_amount(self):
#         from .models import Transaction  # avoid circular import
#         if self.period == "monthly":
#             start = self.start_date.replace(day=1)
#             # handle December to January correctly
#             if start.month == 12:
#                 end = start.replace(year=start.year+1, month=1, day=1) - timezone.timedelta(days=1)
#             else:
#                 end = start.replace(month=start.month+1, day=1) - timezone.timedelta(days=1)
#         else:  # weekly
#             start = self.start_date
#             end = start + timezone.timedelta(days=6)

#         return Transaction.objects.filter(
#             user=self.user,
#             transaction_type="expense",
#             date__range=(start, end)
#         ).aggregate(total=models.Sum("amount"))["total"] or 0

#     def remaining(self):
#         return self.amount - self.spent_amount()

#     @property
#     def overspent(self):
#         return abs(self.remaining()) if self.remaining() < 0 else 0

#     @property
#     def spent_percent(self):
#         return (self.spent_amount() / self.amount) * 100 if self.amount > 0 else 0

#     @property
#     def overspent_percent(self):
#         return (self.overspent / self.amount) * 100 if self.amount > 0 else 0


class Budget(models.Model):
    CATEGORY_CHOICES = [
       
    ('Salary', 'Salary'),
    ('Food', 'Food'),
    ('Transport', 'Transport'),
    ('Shopping', 'Shopping'),
    ('Entertainment', 'Entertainment'),
    ('Other', 'Other'),
]

    

    PERIOD_CHOICES = (
        ("monthly", "Monthly"),
        ("weekly", "Weekly"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="budgets")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    period = models.CharField(max_length=10, choices=PERIOD_CHOICES, default="monthly")
    start_date = models.DateField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} - {self.get_category_display()} - {self.period.capitalize()} Budget: {self.amount}"

    def spent_amount(self):
        from .models import Transaction  # avoid circular import
        if self.period == "monthly":
            start = self.start_date.replace(day=1)
            # handle December to January correctly
            if start.month == 12:
                end = start.replace(year=start.year + 1, month=1, day=1) - timezone.timedelta(days=1)
            else:
                end = start.replace(month=start.month + 1, day=1) - timezone.timedelta(days=1)
        else:  # weekly
            start = self.start_date
            end = start + timezone.timedelta(days=6)

        return Transaction.objects.filter(
            user=self.user,
            transaction_type="expense",
            category=self.category,
            date__range=(start, end)
        ).aggregate(total=models.Sum("amount"))["total"] or 0

    def remaining(self):
        return self.amount - self.spent_amount()

    @property
    def overspent(self):
        return abs(self.remaining()) if self.remaining() < 0 else 0

    @property
    def spent_percent(self):
        return (self.spent_amount() / self.amount) * 100 if self.amount > 0 else 0

    @property
    def overspent_percent(self):
        return (self.overspent / self.amount) * 100 if self.amount > 0 else 0