from rest_framework.routers import SimpleRouter

from payment_list.api.api_views import (
    PaymentDriverReportViewSet,
    PaymentDriverViewSet,
    PaymentPayedToAccountViewSet,
)

app_name = "api_payment_list"

router = SimpleRouter(trailing_slash=True)

router.register(
    r"payment-driver-reports",
    PaymentDriverReportViewSet,
    basename="payment_driver_report",
)

router.register(
    r"payment-driver",
    PaymentDriverViewSet,
    basename="payment_driver",
)

router.register(
    r"payment-payed-to-account",
    PaymentPayedToAccountViewSet,
    basename="payment_payed_to_account",
)

urlpatterns = [] + router.urls
