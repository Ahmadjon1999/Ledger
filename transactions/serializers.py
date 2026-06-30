from rest_framework import serializers

from decimal import Decimal

from django.conf import settings
from .models import Category, Transaction

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']




class TransactionSerializer(serializers.ModelSerializer):
    description = serializers.CharField(required=False, allow_null=True)
    date = serializers.DateTimeField(required=False)

    class Meta:
        model = Transaction
        fields = ['id', 'type', 'amount', 'currency', 'payment_method',  'category', 'description', 'date']
        read_only_fields = ['id']

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Summa 0 dan katta bo'lsin")
        return round(value, 2)


    def validate_currency(self, value):
        if value.upper() not in settings.CURRENCY_RATES:
            raise serializers.ValidationError("Noto'g'ri valyuta. Faqat: SUM, USD, EUR, RUB")
        return value.upper()


    def to_representation(self, instance):# responsedan avval malumotlar ozgaradi
        data = super().to_representation(instance)
        currency = instance.currency.upper()

        # SUM dan currency ga aylantir
        rate = Decimal(str(settings.CURRENCY_RATES[currency]))
        data['amount'] = round(instance.amount / rate, 2)

        return data


    def create(self, validated_data):
        currency = validated_data['currency']
        amount = validated_data['amount']


        rate = Decimal(str(settings.CURRENCY_RATES[currency.upper()]))
        validated_data['amount'] = amount * rate

        return super().create(validated_data)



