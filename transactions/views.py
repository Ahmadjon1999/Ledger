import os

from rest_framework.viewsets import ModelViewSet
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum
from decimal import Decimal
from rest_framework.response import Response
from django.http import FileResponse
from .reports import generate_pdf
from rest_framework import status
import tempfile
from users.tasks import send_pdf_to_telegram

from .models import Category, Transaction
from .serializers import CategorySerializer, TransactionSerializer
from config.settings import CURRENCY_RATES



class CategoryViewSet(ModelViewSet):
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)

    def perform_create(self, serializer): # userni avtomatik saqlaydi , avval user=request.user qilar edim
        serializer.save(user=self.request.user)



class TransactionViewSet(ModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Transaction.objects.filter(user=self.request.user)

        type = self.request.query_params.get('type')
        category = self.request.query_params.get('category')
        payment_method = self.request.query_params.get('payment_method')

        if type:
            queryset = queryset.filter(type=type)
        if category:
            queryset = queryset.filter(category__id=category)
        if payment_method:
            queryset = queryset.filter(payment_method=payment_method)

        return queryset.order_by('-date')



    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class StatisticsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        period = request.query_params.get('period', 'month')
        currency = request.query_params.get('currency', 'SUM').upper()
        payment_method = request.query_params.get('payment_method')
        date_param = request.query_params.get('date')

        if currency not in CURRENCY_RATES:
            return Response({"message": "Noto'g'ri valyuta"}, status=status.HTTP_400_BAD_REQUEST)

        transactions = Transaction.objects.filter(user=request.user)

        if date_param:
            transactions = transactions.filter(date__date=date_param)
        else:
            now = timezone.now()
            if period == 'day':
                start_date = now - timedelta(days=1)
            elif period == 'week':
                start_date = now - timedelta(weeks=1)
            elif period == 'year':
                start_date = now - timedelta(days=365)
            elif period == 'all':
                start_date = None
            else:
                start_date = now - timedelta(days=30)

            if start_date:
                transactions = transactions.filter(date__gte=start_date)

        if payment_method:
            transactions = transactions.filter(payment_method=payment_method)

        income = transactions.filter(type='income').aggregate(total=Sum('amount'))['total'] or 0
        expense = transactions.filter(type='expense').aggregate(total=Sum('amount'))['total'] or 0

        rate = Decimal(str(CURRENCY_RATES[currency]))
        income = round(income / rate, 2)
        expense = round(expense / rate, 2)
        balance = round(income - expense, 2)

        def category_percent(type):
            cats = transactions.filter(type=type).values('category__name').annotate(total=Sum('amount'))
            total = sum(c['total'] for c in cats) or 1
            return {c['category__name']: f"{round(c['total']/total*100)}%" for c in cats}

        return Response({
            "period": period if not date_param else date_param,
            "currency": currency,
            "payment_method": payment_method or "all",
            "income": income,
            "expense": expense,
            "balance": balance,
            "income_by_category": category_percent('income'),
            "expense_by_category": category_percent('expense'),
        })



class ReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        period = request.query_params.get('period', 'month')
        currency = request.query_params.get('currency', 'SUM').upper()
        payment_method = request.query_params.get('payment_method')

        now = timezone.now()
        if period == 'day':
            start_date = now - timedelta(days=1)
        elif period == 'week':
            start_date = now - timedelta(weeks=1)
        elif period == 'year':
            start_date = now - timedelta(days=365)
        elif period == 'all':
            start_date = None
        else:
            start_date = now - timedelta(days=30)

        transactions = Transaction.objects.filter(user=request.user)
        if start_date:
            transactions = transactions.filter(date__gte=start_date)
        if payment_method:
            transactions = transactions.filter(payment_method=payment_method)
        transactions = transactions.order_by('date')

        pdf_buf = generate_pdf(transactions, period, currency)

        # Vaqtinchalik faylga saqlash
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
            tmp.write(pdf_buf.getvalue())
            tmp_path = tmp.name

        # Foydalanuvchining Telegram ID sini user modelidan olamiz (agar sizda shunday maydon bo'lsa)
        chat_id = getattr(request.user, 'telegram_id', None)

        if chat_id:
            send_pdf_to_telegram.delay(chat_id, tmp_path, f"Sizning {period} uchun hisobotingiz")
            return Response({"message": "Hisobot Telegram botingizga yuborilmoqda!"}, status=status.HTTP_200_OK)
        else:
            return Response({"error": "Telegram ID topilmadi!"}, status=status.HTTP_400_BAD_REQUEST)