from rest_framework import serializers

from driver.models import Driver
from payment_list.models import (
    PaymentDriver,
    PaymentDriverReport,
    PaymentPayedToAccount,
)


class DriverSerializer(serializers.ModelSerializer):
    class Meta:
        model = Driver
        fields = ["id", "first_name", "last_name"]


class PaymentPayedToAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentPayedToAccount
        fields = "__all__"


class PaymentPayedToAccountFormSerializer(serializers.ModelSerializer):
    amount = serializers.DecimalField(max_digits=10, decimal_places=6)

    class Meta:
        model = PaymentPayedToAccount
        fields = ["id", "amount"]
        read_only_fields = ["id"]


class PaymentDriverSerializer(serializers.ModelSerializer):
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    down_payment = serializers.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        model = PaymentDriver
        fields = "__all__"
        read_only_fields = ["id"]


class PaymentDriverFormSerializer(PaymentDriverSerializer):
    report = serializers.SlugRelatedField(
        slug_field="id", queryset=PaymentDriverReport.objects.all()
    )


class PaymentDriverReportListSerializer(serializers.ModelSerializer):
    down_payment = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True
    )
    driver = DriverSerializer()
    left_to_pay = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True
    )
    payed_to_driver = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True
    )
    total_payed_to_driver = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True
    )
    total_amount = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True
    )

    class Meta:
        model = PaymentDriverReport
        fields = [
            "id",
            "down_payment",
            "driver",
            "left_to_pay",
            "note",
            "payed_to_driver",
            "total_payed_to_driver",
            "total_amount",
        ]


class PaymentDriverReportSerializer(serializers.ModelSerializer):
    payments_driver = PaymentDriverSerializer(many=True)

    class Meta:
        model = PaymentDriverReport
        fields = ["id", "note", "payments_driver"]
