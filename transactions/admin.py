from django.contrib import admin
from .models import Category, Transaction


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'user']
    search_fields = ['name']
    list_filter = ['user']


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['date', 'type', 'amount', 'currency', 'payment_method', 'category', 'user']
    list_filter = ['type', 'currency', 'payment_method', 'category', 'date', 'user']
    search_fields = ['description', 'category__name']
    ordering = ['-date']
    date_hierarchy = 'date'