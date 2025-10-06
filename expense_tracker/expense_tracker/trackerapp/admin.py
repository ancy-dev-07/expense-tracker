from django.contrib import admin

from .models import Transaction, Budget


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'user', 'transaction_type', 'category',
        'amount', 'date', 'description',
        'user_total_income', 'user_total_expense', 'user_balance'
    )
    list_filter = ('transaction_type', 'category', 'date')
    search_fields = ('user__username', 'description', 'category')
    ordering = ('-date',)

    def user_total_income(self, obj):
        return Transaction.total_income(obj.user)
    user_total_income.short_description = "Total Income"

    def user_total_expense(self, obj):
        return Transaction.total_expense(obj.user)
    user_total_expense.short_description = "Total Expense"

    def user_balance(self, obj):
        return Transaction.balance(obj.user)
    user_balance.short_description = "Balance"



@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ("user", "amount", "period", "start_date", "spent_amount", "remaining")
    list_filter = ("period", "start_date")
    search_fields = ("user__username",)