from rest_framework import serializers
from .models import (
    Expense, 
    Category, 
    ReccuringExpense,
    Income,
    RecurringIncome,
    Budget,
)


class ExpenseSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Expense
        fields ='__all__'
        read_only_fields = ['user','is_deleted', 'created_at']
        
class ExpenseUpdateSerilaizer(serializers.ModelSerializer):
    class Meta:
        model = Expense
        exclude = ["user", "is_deleted","created_at"]
        
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id','name']
        
class ReccuringExpenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReccuringExpense
        fields = '__all__'
        read_only_fields = ['user', 'next_due_date', 'created_at']
        
    def create(self, validated_data):
        validated_data['next_due_date'] = validated_data['start_date']
        return super().create(validated_data)
    
class IncomeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Income
        fields = '__all__'
        read_only_fields = ['user', 'is_deleted', 'created_at']

class IncomeUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Income
        exclude = ['user', 'is_deleted', 'created_at']
        
class RecurringIncomeSerializer(serializers.ModelSerializer):

    class Meta:
        model = RecurringIncome
        fields = '__all__'
        read_only_fields = ['user', 'next_due_date', 'created_at']

    def create(self, validated_data):
        validated_data['next_due_date'] = validated_data['start_date']
        return super().create(validated_data)

class BudgetSerializer(serializers.ModelSerializer):

    class Meta:
        model = Budget
        fields = '__all__'
        read_only_fields = ['user', 'created_at']
        


        
    
    