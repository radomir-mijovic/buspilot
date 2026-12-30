from decimal import Decimal

from django.db import models

from common.models import CreatedUpdatedAtTimestampMixin, DateModelMixin


class PaymentDriverReport(models.Model):
    driver = models.OneToOneField(
        "driver.Driver",
        on_delete=models.CASCADE,
        related_name="payment_reports",
    )
    note = models.TextField(blank=True)

    def __str__(self) -> str:
        return self.driver.last_name

    def __repr__(self) -> str:
        return f"<PaymentDriverReport id={self.pk!r}>"


class PaymentDriver(DateModelMixin, models.Model):
    """Payment related to each driver per ride"""

    agency = models.CharField(max_length=100, blank=True)
    amount = models.DecimalField(default=Decimal("0"), decimal_places=6, max_digits=10)
    daily_wage = models.DecimalField(
        default=Decimal("0"),
        decimal_places=6,
        max_digits=10,
        help_text="Daily subsistence allowance (Dnevnica)",
    )
    down_payment = models.DecimalField(
        default=Decimal("0"),
        decimal_places=6,
        max_digits=10,
        help_text="general money paid ahead of ride (Akontacija)",
    )
    laps = models.IntegerField(
        default=1, help_text="How many of same rides driven has finished"
    )
    note = models.CharField(max_length=100, blank=True)
    relation = models.CharField(max_length=100, blank=True)
    report = models.ForeignKey(
        PaymentDriverReport,
        on_delete=models.CASCADE,
        related_name="payments_driver",
        blank=True,
        null=True,
    )
    vehicle = models.CharField(max_length=50, blank=True)

    def __str__(self) -> str:
        return f"{self.report.driver.last_name} {self.amount}"

    def __repr__(self) -> str:
        return f"<PaymentList id={self.pk!r} driver={self.report.driver.first_name} {self.amount}>"


class PaymentPayedToAccount(
    DateModelMixin, CreatedUpdatedAtTimestampMixin, models.Model
):
    amount = models.DecimalField(default=Decimal("0"), decimal_places=6, max_digits=10)
    report = models.ForeignKey(
        PaymentDriverReport,
        on_delete=models.CASCADE,
        related_name="payed_to_account",
        blank=True,
        null=True,
    )

    def __str__(self) -> str:
        return str(self.amount)

    def __repr__(self) -> str:
        return (
            f"<PaymentToAccount id={self.pk!r} driver={self.report.driver.last_name}>"
        )
