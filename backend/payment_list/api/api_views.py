from decimal import Decimal

from django.db.models import (
    DecimalField,
    ExpressionWrapper,
    F,
    OuterRef,
    Q,
    QuerySet,
    Subquery,
    Sum,
    Value,
)
from django.db.models.functions import Coalesce
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from auth.permissions import AdminPermission
from payment_list.api.serializers import (
    PaymentDriverFormSerializer,
    PaymentDriverReportListSerializer,
    PaymentDriverSerializer,
    PaymentPayedToAccountFormSerializer,
    PaymentPayedToAccountSerializer,
)
from payment_list.models import (
    PaymentDriver,
    PaymentDriverReport,
    PaymentPayedToAccount,
)


class PaymentDriverReportViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated, AdminPermission]
    serializer_class = PaymentDriverReportListSerializer

    def get_queryset(self) -> QuerySet[PaymentDriverReport]:
        qs = PaymentDriverReport.objects.select_related("driver").filter(
            driver__company=self.request.user.company
        )

        money = DecimalField(max_digits=12, decimal_places=6)
        zero = Value(Decimal("0"), output_field=money)

        payments = self._filter_period(
            PaymentDriver.objects.filter(report=OuterRef("pk"))
        )
        to_account = self._filter_period(
            PaymentPayedToAccount.objects.filter(report=OuterRef("pk"))
        )

        qs = (
            qs.annotate(
                total_amount=Coalesce(
                    Subquery(self._sum(payments, "amount"), output_field=money), zero
                ),
                down_payment=Coalesce(
                    Subquery(self._sum(payments, "down_payment"), output_field=money),
                    zero,
                ),
                payed_to_driver=Coalesce(
                    Subquery(self._sum(to_account, "amount"), output_field=money), zero
                ),
            )
            .annotate(
                total_payed_to_driver=ExpressionWrapper(
                    F("down_payment") + F("payed_to_driver"), output_field=money
                ),
            )
            .annotate(
                left_to_pay=ExpressionWrapper(
                    ( F("total_amount") - F("total_payed_to_driver") ), output_field=money
                ),
            )
        )

        if search := self.request.query_params.get("search"):
            qs = qs.filter(
                Q(driver__first_name__icontains=search)
                | Q(driver__last_name__icontains=search)
            )

        return qs.order_by("driver__last_name")

    @staticmethod
    def _sum(qs, field: str):
        return qs.values("report").annotate(total=Sum(field)).values("total")

    def _filter_period(self, qs) -> Q:
        params = self.request.query_params
        if year := params.get("year"):
            qs = qs.filter(date__year=int(year))
        if month := params.get("month"):
            qs = qs.filter(date__month=int(month))

        return qs

    @action(methods=["GET"], detail=True, url_path="driver-payments")
    def driver_payments(self, request, *args, **kwargs):
        qs = self.get_object().payments_driver
        params = self.request.query_params

        if year := params.get("year"):
            qs = qs.filter(date__year=int(year))
        if month := params.get("month"):
            qs = qs.filter(date__month=int(month))

        serializer = PaymentDriverSerializer(qs, many=True)
        return Response(serializer.data)

    @action(methods=["POST"], detail=True, url_path="payed-to-account-create")
    def payed_to_account_create(self, request, *args, **kwargs):
        report = self.get_object()
        params = self.request.query_params
        year, month = params.get("year"), params.get("month")
        if not year or not month:
            return Response(
                {"error": "year and month must be sent as query params"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = PaymentPayedToAccountFormSerializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)

        payed_to_account = report.payed_to_account.filter(
            date__year=int(year),
            date__month=int(month),
        ).first()

        if payed_to_account is not None:
            serializer.update(payed_to_account, serializer.validated_data)
        else:
            serializer.save(report=report, date=f"{year}-{month}-01")
        return Response(serializer.data)


class PaymentDriverViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, AdminPermission]
    serializer_class = PaymentDriverSerializer

    def get_queryset(self) -> QuerySet[PaymentDriver]:
        return PaymentDriver.objects.filter(
            report__driver__company=self.request.user.company
        )

    def get_serializer_class(self):
        if self.action in ["create", "update", "partial_update"]:
            return PaymentDriverFormSerializer
        return self.serializer_class


class PaymentPayedToAccountViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, AdminPermission]
    serializer_class = PaymentPayedToAccountSerializer

    def get_queryset(self) -> QuerySet[PaymentPayedToAccount]:
        return PaymentPayedToAccount.objects.filter(
            report__driver__company=self.request.user.company
        )

    def get_serializer_class(self):
        if self.action in ["create", "update", "partial_update"]:
            return PaymentPayedToAccountFormSerializer
        return self.serializer_class
