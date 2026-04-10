from datetime import timedelta, date
from .models import (
    ReccuringExpense, 
    Expense,
    RecurringIncome,
    Income,
)


def generate_recurring_expenses(user):
    today = date.today()
    
    reccuring_expenses = ReccuringExpense.objects.filter(
        user = user,
        is_active = True,
        next_due_date__lte = today
    )
    
    for rec in reccuring_expenses:
        #create actual expense
        Expense.objects.create(
            user=user,
            amount=rec.amount,
            description=rec.description,
            category=rec.category,
            payment_method=rec.payment_method,
            date=rec.next_due_date,
            note=rec.note
        )
        
        #update next_due_date
        if rec.frequency == 'DAILY':
            rec.next_due_date += timedelta(days=1)
        elif rec.frequency == 'WEEKLY':
            rec.next_due_date += timedelta(days=7)
        elif rec.frequency == 'MONTHLY':
            rec.next_due_date += timedelta(days=30)
        rec.save()

def generate_recurring_income(user):

    today = date.today()

    recurring_incomes = RecurringIncome.objects.filter(
        user=user,
        is_active=True,
        next_due_date__lte=today
    )

    for rec in recurring_incomes:

        # Create income
        Income.objects.create(
            user=user,
            amount=rec.amount,
            source=rec.source,
            category=rec.category,
            date=rec.next_due_date,
            note=rec.note
        )

        #  Update next_due_date
        if rec.frequency == 'DAILY':
            rec.next_due_date += timedelta(days=1)

        elif rec.frequency == 'WEEKLY':
            rec.next_due_date += timedelta(days=7)

        elif rec.frequency == 'MONTHLY':
            rec.next_due_date += timedelta(days=30)

        rec.save()