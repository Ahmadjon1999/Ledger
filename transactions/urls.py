from rest_framework.routers import DefaultRouter
from django.urls import path

from . import views

router = DefaultRouter()
router.register('categories', views.CategoryViewSet, basename='category')
router.register('transactions', views.TransactionViewSet, basename='transaction')

urlpatterns = router.urls + [
    path('statistics/', views.StatisticsView.as_view()),
    path('report/', views.ReportView.as_view()),
]





# dbdb58d4-c483-449b-94ae-56932c473744
# http://68.183.128.36:8000/transaction/report/

# {
#     "name": "Oziq-ovqat"
# }





# {
#     "type": "expense",
#     "amount": 50000,
#     "currency": "SUM",
#     "payment_method": "card",
#     "category": "uuid",
#     "description": "Test"
#     "date": "2026-06-24T18:00:00"
# }


# GET /transaction/categories/ — list
# POST /transaction/categories/ — create
# GET /transaction/categories/{id}/ — detail
# PUT /transaction/categories/{id}/ — update
# PATCH /transaction/categories/{id}/ — partial update
# DELETE /transaction/categories/{id}/ — delete


# /transaction/statistics/?date=2026-06-18
# /transaction/statistics/?period=day — kunlik
# /transaction/statistics/?period=week — haftalik
# /transaction/statistics/?period=month — oylik (default)


# GET /transaction/transactions/?type=expense
# GET /transaction/transactions/?payment_method=card
# GET /transaction/transactions/?type=expense&payment_method=cash
# GET /transaction/transactions/?category=uuid&payment_method=card
# GET /transaction/transactions/?type=income
# GET /transaction/transactions/?type=expense&category=uuid

# GET http://127.0.0.1:8000/transaction/transactions/?page=1
# GET http://127.0.0.1:8000/transaction/transactions/?page=2

# GET http://127.0.0.1:8000/transaction/transactions/?type=income&page=1