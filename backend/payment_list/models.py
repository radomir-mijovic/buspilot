from decimal import Decimal

from django.db import models


class PaymentList(models.Model):
    """Payment list related to each driver per ride"""

    driver = models.ForeignKey("driver.Driver", on_delete=models.CASCADE)
    given_to_driver = models.DecimalField(
        default=Decimal("0"), decimal_places=6, max_digits=10
    )
    paid_to_account = models.DecimalField(
        default=Decimal("0"), decimal_places=6, max_digits=10
    )
    deposit = models.DecimalField(default=Decimal("0"), decimal_places=6, max_digits=10)
    down_payment = models.DecimalField(
        default=Decimal("0"),
        decimal_places=6,
        max_digits=10,
        help_text="general money paid ahead of ride",
    )
    laps = models.IntegerField(
        default=1, help_text="How many of same rides driven has finished"
    )
    daily_wage = models.DecimalField(
        default=Decimal("0"),
        decimal_places=6,
        max_digits=10,
        help_text="Daily subsistence allowance (Dnevnica)",
    )
    notes = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"{self.driver.first_name} {self.driver.last_name}"

    def __repr__(self) -> str:
        return f"<PaymentList id={self.pk!r} driver={self.driver.first_name} {self.driver.last_name}>"
