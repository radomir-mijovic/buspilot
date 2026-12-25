from django.urls import path

from .views import payment_list_view

app_name = "payment_list"


urlpatterns = [
    path("payment-list", payment_list_view, name="payment_list"),
]
