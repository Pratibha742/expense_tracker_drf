from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
from django.db.models import Sum
from datetime import datetime, timedelta
from.models import Expense, Category, Income, Budget
from .serializers import (
    ExpenseSerializer, 
    ExpenseUpdateSerilaizer, 
    CategorySerializer,
    ReccuringExpenseSerializer,
    IncomeSerializer,
    IncomeUpdateSerializer,
    RecurringIncomeSerializer,
    BudgetSerializer,
)
from .utils import generate_recurring_expenses, generate_recurring_income
from collections import defaultdict
from drf_yasg.utils import swagger_auto_schema 


class AddExpenseView(APIView):
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(request_body=ExpenseSerializer)
    def post(self,request):
        generate_recurring_expenses(request.user)
        
        queryset = Expense.objects.filter(
            user = request.user,
            is_deleted= False
        )
        serializer = ExpenseSerializer(data = request.data)
        
        if serializer.is_valid():
            serializer.save(user = request.user)
            return Response(serializer.data, status=201)
        return Response(serializer.errors,status=400)
    
class EditExpensiveView(APIView):
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(request_body=ExpenseUpdateSerilaizer)
    def put(self, request, expense_id):
        try:
            expense = Expense.objects.get(
                id = expense_id,
                user = request.user,
                is_deleted = False
            )
        except Expense.DoesNotExist:
            return Response({"error": "Expense not found"}, status=404)
        
        serializer = ExpenseUpdateSerilaizer(
            expense,
            data = request.data,
            partial = True
        )
        
        if serializer.is_valid():
            serializer.save()
            return Response({
                "message":"Expanse Updated",
                "data": serializer.data
            })
            
        return Response(serializer.errors,status=400)

class DeleteExpenseView(APIView):
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema()
    def delete(self, request, expense_id):
        try:
            expense = Expense.objects.get(
                id = expense_id,
                user = request.user,
                is_deleted = False
            )
        except Expense.DoesNotExist:
            return Response({"error":"Expense not Found"}, status=404)
        
        expense.is_deleted = True
        expense.save()
        return Response({"message":"Expense deleted Successfully"})   
    
class ExpensePagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    
class ListExpensiveView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        # Generate recurring expenses
        from .utils import generate_recurring_expenses
        generate_recurring_expenses(user)

        # Base queryset
        queryset = Expense.objects.filter(
            user=user,
            is_deleted=False
        )

        # Search (description + note)
        search = request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(description__icontains=search) |
                Q(note__icontains=search)
            )

        # Date Range Filter
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')

        if start_date and end_date:
            queryset = queryset.filter(date__range=[start_date, end_date])

        #  Amount Range Filter
        min_amount = request.GET.get('min_amount')
        max_amount = request.GET.get('max_amount')

        if min_amount:
            queryset = queryset.filter(amount__gte=min_amount)

        if max_amount:
            queryset = queryset.filter(amount__lte=max_amount)

        #  Category Filter (single + multiple support)
        categories = request.GET.getlist('category')
        if categories:
            queryset = queryset.filter(category_id__in=categories)

        #  Payment Method Filter
        payment_method = request.GET.get('payment_method')
        if payment_method:
            queryset = queryset.filter(payment_method=payment_method)

        #  Sorting (latest first)
        queryset = queryset.order_by('-date')

        #  Pagination (using your custom paginator)
        paginator = ExpensePagination()
        result_page = paginator.paginate_queryset(queryset, request)

        serializer = ExpenseSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data)
    
class CreateCategoryView(APIView):
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(request_body=CategorySerializer)
    def post(self,request):
        name = request.data.get('name')
        
        if not name:
            return Response({"error":"Name is required"}, status=400)
        #prevent duplicate for same user
        exists = Category.objects.filter(
            name__iexact =  name,
            user = request.user
        ).exists()
        
        if exists:
            return Response({"error":"Category already exists"}, status= 400)
        
        category = Category.objects.create(
            name = name,
            user = request.user
        )
        
        return Response({
            "message":"Category Created",
            "id": category.id,
            "name": category.name
        })
        
class ListCategoryView(APIView):
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema()
    def get(self, request):
        categories = Category.objects.filter(
            Q(user=request.user) | Q(user__isnull = True)
        )
        serializer = CategorySerializer(categories, many = True)
        
        return Response(serializer.data)
    
class DeleteCategoryView(APIView):
    permission_classes = [IsAuthenticated]
    
    def delete(self, request, category_id):
        try:
            category = Category.objects.get(
                id = category_id,
                user = request.user
            )
        except Category.DoesNotExist:
            return Response({"error": "Category not found"},status= 404)
        
        category.delete()
        return Response({"message":"Category deleted"})
    
class CreateReccuringExpenseView(APIView):
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(request_body=ReccuringExpenseSerializer)
    def post(self, request):
        serializer = ReccuringExpenseSerializer(data = request.data)
        
        if serializer.is_valid():
            serializer.save(user = request.user)
            return Response({
                "message": "Reccuring expense created",
                "data": serializer.data
            }, status=201)
        return  Response(serializer.errors, status=400)

class AddIncomeView(APIView):
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(request_body=IncomeSerializer)
    def post(self, request):
        serializer = IncomeSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=201) 
        return Response(serializer.errors,status=400)    

class IncomePagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    
    
class ListIncomeView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        
        generate_recurring_income(request.user)
        
        queryset = Income.objects.filter(
            user=request.user,
            is_deleted=False
        )
 # 1. Date Range
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')

        if start_date and end_date:
            queryset = queryset.filter(date__range=[start_date, end_date])

        # 2. Category Filter
        category = request.GET.get('category')
        if category:
            queryset = queryset.filter(category_id=category)

        # 3. Source Filter
        source = request.GET.get('source')
        if source:
            queryset = queryset.filter(source__icontains=source)

        # 🔽 Sorting
        queryset = queryset.order_by('-date')

        # 📦 Pagination
        paginator = IncomePagination()
        result_page = paginator.paginate_queryset(queryset, request)

        serializer = IncomeSerializer(result_page, many=True)

        return paginator.get_paginated_response(serializer.data)
    
    
class EditIncomeView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(request_body=IncomeUpdateSerializer)
    def put(self, request, income_id):

        try:
            income = Income.objects.get(
                id=income_id,
                user=request.user,
                is_deleted=False
            )
        except Income.DoesNotExist:
            return Response({"error": "Income not found"}, status=404)

        serializer = IncomeUpdateSerializer(
            income,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response({
                "message": "Income updated",
                "data": serializer.data
            })

        return Response(serializer.errors, status=400)
    
class DeleteIncomeView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, income_id):

        try:
            income = Income.objects.get(
                id=income_id,
                user=request.user,
                is_deleted=False
            )
        except Income.DoesNotExist:
            return Response({"error": "Income not found"}, status=404)

        income.is_deleted = True
        income.save()

        return Response({"message": "Income deleted successfully"})
    
class CreateRecurringIncomeView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(request_body=RecurringIncomeSerializer)
    def post(self, request):

        serializer = RecurringIncomeSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response({
                "message": "Recurring income created",
                "data": serializer.data
            }, status=201)

        return Response(serializer.errors, status=400)
    
class AnalyticsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        # Total Income
        total_income = Income.objects.filter(
            user=user,
            is_deleted=False
        ).aggregate(total=Sum('amount'))['total'] or 0

        # Total Expense
        total_expense = Expense.objects.filter(
            user=user,
            is_deleted=False
        ).aggregate(total=Sum('amount'))['total'] or 0

        # Savings
        savings = total_income - total_expense

        # Category-wise Expense
        category_data = Expense.objects.filter(
            user=user,
            is_deleted=False
        ).values('category__name').annotate(
            total=Sum('amount')
        )

        return Response({
            "total_income": total_income,
            "total_expense": total_expense,
            "savings": savings,
            "category_breakdown": category_data
        })
        
class CreateBudgetView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(request_body=BudgetSerializer)
    def post(self, request):

        serializer = BudgetSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response({
                "message": "Budget created",
                "data": serializer.data
            }, status=201)

        return Response(serializer.errors, status=400)
    
class BudgetTrackingView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):

        user = request.user

        budgets = Budget.objects.filter(user=user)

        result = []

        for budget in budgets:

            #  Calculate period range
            start_date = budget.start_date

            if budget.period == 'MONTHLY':
                end_date = start_date + timedelta(days=30)
            else:
                end_date = start_date + timedelta(days=7)

            # Expense filter
            expenses = Expense.objects.filter(
                user=user,
                is_deleted=False,
                date__range=[start_date, end_date]
            )

            # Category filter (if exists)
            if budget.category:
                expenses = expenses.filter(category=budget.category)

            total_spent = expenses.aggregate(total=Sum('amount'))['total'] or 0

            remaining = budget.amount - total_spent

            percent_used = (total_spent / budget.amount) * 100 if budget.amount > 0 else 0

            result.append({
                "budget_id": budget.id,
                "category": budget.category.name if budget.category else "Overall",
                "budget_amount": budget.amount,
                "spent": total_spent,
                "remaining": remaining,
                "percent_used": round(percent_used, 2)
            })

        return Response(result)
    
class FinancialReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        # Filters
        month = request.GET.get('month')
        year = request.GET.get('year')

        today = datetime.today()

        if month and year:
            start_date = datetime(int(year), int(month), 1)
            end_date = start_date + timedelta(days=30)
        else:
            # default = current month
            start_date = datetime(today.year, today.month, 1)
            end_date = start_date + timedelta(days=30)

        # Income
        incomes = Income.objects.filter(
            user=user,
            is_deleted=False,
            date__range=[start_date, end_date]
        )

        total_income = incomes.aggregate(total=Sum('amount'))['total'] or 0

        # Expenses
        expenses = Expense.objects.filter(
            user=user,
            is_deleted=False,
            date__range=[start_date, end_date]
        )

        total_expense = expenses.aggregate(total=Sum('amount'))['total'] or 0

        # Savings
        savings = total_income - total_expense

        # Category Breakdown
        category_data = expenses.values('category__name').annotate(
            total=Sum('amount')
        )

        category_breakdown = []
        for item in category_data:
            percent = (item['total'] / total_expense * 100) if total_expense > 0 else 0
            category_breakdown.append({
                "category": item['category__name'],
                "total": item['total'],
                "percentage": round(percent, 2)
            })

        # Daily Average
        days = (end_date - start_date).days or 1
        daily_avg = total_expense / days

        # Most Spent Category
        most_spent = max(category_breakdown, key=lambda x: x['total'], default=None)

        return Response({
            "period": f"{start_date.date()} to {end_date.date()}",
            "total_income": total_income,
            "total_expense": total_expense,
            "savings": savings,
            "daily_average_spending": round(daily_avg, 2),
            "most_spent_category": most_spent,
            "category_breakdown": category_breakdown
        })
        
class WeeklyReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self , request):
        user = request.user
        
        end_date = datetime.today()
        start_date = end_date - timedelta(days=7)
        
        #Income
        incomes = Income.objects.filter(
            user = user,
            is_deleted = False,
            date__range = [start_date, end_date]
        )
        total_income = incomes.aggregate(total=Sum('amount'))['total'] or 0
        
        #Expense
        expenses = Expense.objects.filter(
            user = user,
            is_deleted = False,
            date__range = [start_date, end_date]
        )
        total_expense = expenses.aggregate(total = Sum('amount'))['total'] or 0
        
        #savings
        savings = total_income - total_expense
        
        #category breakdown
        category_data = expenses.values('category__name').annotate(
            total =Sum('amount')
        )
        
        return Response({
            "period":f"{start_date.date()} to {end_date.date()}",
            "total_income": total_income,
            "total_expense": total_expense,
            "savings": savings,
            "category_breakdown": category_data
        })
        
class BudgetHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        budgets = Budget.objects.filter(user=user).order_by('-start_date')

        data = []

        for b in budgets:
            data.append({
                "id": b.id,
                "category": b.category.name if b.category else "Overall",
                "amount": b.amount,
                "period": b.period,
                "start_date": b.start_date
            })

        return Response(data)