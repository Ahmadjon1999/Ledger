from django.utils import timezone

from django.db import models

from users.models import BaseColumns, CustomUser


class Category(BaseColumns):
    name = models.CharField(verbose_name="Categorya", max_length=100)
    user = models.ForeignKey(verbose_name="Kimdan", to=CustomUser, on_delete=models.CASCADE)

    def __str__(self):
        return self.name



class Transaction(BaseColumns):
    class TransactionType(models.TextChoices):
        INCOME = 'income', 'Kirim'
        EXPENSE = 'expense', 'Chiqim'

    class Currency(models.TextChoices):
        SUM = 'SUM', "So'm"
        USD = 'USD', 'Dollar'
        EUR = 'EUR', 'Euro'
        RUB = 'RUB', 'Rubl'

    class PaymentMethod(models.TextChoices):
        CASH = 'cash', 'Naqd'
        CARD = 'card', 'Karta'



    type = models.CharField(max_length=7, choices=TransactionType.choices, default=TransactionType.INCOME)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, choices=Currency.choices, default=Currency.SUM)
    payment_method = models.CharField(max_length=4, choices=PaymentMethod.choices, default=PaymentMethod.CASH)
    category = models.ForeignKey(to=Category, on_delete=models.PROTECT)
    user = models.ForeignKey(to=CustomUser, on_delete=models.CASCADE)
    description = models.TextField(null=True, blank=True)
    date = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.type}   {self.amount}"

