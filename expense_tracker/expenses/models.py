from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

class Category(models.Model):
    name = models.CharField(max_length=100)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null= True, blank= True)
    def __str__(self):
        return self.name
    
class Expense(models.Model):
    PAYMENT_CHOICES = [
        ('CASH','cash'),
        ('CREDIT','credit'),
        ('DEBIT','Debit Card'),
        ('UPI','UPI'),
        ('BANK','Bank Transfer'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.CharField(max_length=255)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    
    payment_method = models.CharField(max_length=10 ,choices=PAYMENT_CHOICES)
    date = models.DateField()
    
    note = models.TextField(null=True, blank=True)
    is_deleted = models.BooleanField(default=False)  #softdelete
    created_at = models.DateTimeField(auto_now_add=True)
    
class ReccuringExpense(models.Model):
    FREQUENCY_CHOICES = [
        ('DAILY', 'Daily'),
        ('WEEKLY', 'Weekly'),
        ('MONTHLY','Monthly'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.CharField(max_length=255)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null= True)
    payment_method = models.CharField(max_length=10, choices=Expense.PAYMENT_CHOICES)
    frequency = models.CharField(max_length=10, choices= FREQUENCY_CHOICES)
    start_date = models.DateField()
    next_due_date = models.DateField()
    note = models.TextField(null= True, blank= True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
class IncomeCategory(models.Model):
    name = models.CharField(max_length=100)
    user = models.ForeignKey(User, on_delete= models.CASCADE, null=True, blank=True)
        
    def __str__(self):
        return self.name
    
class Income(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    source = models.CharField(max_length=255)
        
    category = models.ForeignKey(
        IncomeCategory,
        on_delete=models.SET_NULL,
        null= True,
                                         
    )
    date = models.DateField()
    note = models.TextField(null=True,blank=True)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
class RecurringIncome(models.Model):

    FREQUENCY_CHOICES = [
        ('DAILY', 'Daily'),
        ('WEEKLY', 'Weekly'),
        ('MONTHLY', 'Monthly'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    amount = models.DecimalField(max_digits=10, decimal_places=2)

    source = models.CharField(max_length=255)

    category = models.ForeignKey(
        IncomeCategory,
        on_delete=models.SET_NULL,
        null=True
    )

    frequency = models.CharField(max_length=10, choices=FREQUENCY_CHOICES)

    start_date = models.DateField()
    next_due_date = models.DateField()

    note = models.TextField(null=True, blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    
    
class Budget(models.Model):

    PERIOD_CHOICES = [
        ('WEEKLY', 'Weekly'),
        ('MONTHLY', 'Monthly'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )  # null = overall budget

    amount = models.DecimalField(max_digits=10, decimal_places=2)

    period = models.CharField(max_length=10, choices=PERIOD_CHOICES)

    start_date = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)
      
    
    
