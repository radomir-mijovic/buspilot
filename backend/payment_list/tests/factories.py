import datetime
from decimal import Decimal

import factory
from factory.django import DjangoModelFactory

from driver.tests.factories import DriverFactory

from ..models import PaymentDriver, PaymentDriverReport, PaymentPayedToAccount


class PaymentDriverReportFactory(DjangoModelFactory):
    class Meta:
        model = PaymentDriverReport
        # Creating a Driver already creates its empty report (driver post_save signal),
        # so reuse that report instead of inserting a second one for the same driver.
        django_get_or_create = ("driver",)

    driver = factory.SubFactory(DriverFactory)


class PaymentDriverFactory(DjangoModelFactory):
    class Meta:
        model = PaymentDriver

    report = factory.SubFactory(PaymentDriverReportFactory)
    date = datetime.date(2026, 12, 10)
    amount = Decimal("100")
    down_payment = Decimal("0")


class PaymentPayedToAccountFactory(DjangoModelFactory):
    class Meta:
        model = PaymentPayedToAccount

    report = factory.SubFactory(PaymentDriverReportFactory)
    date = datetime.date(2026, 12, 1)
    amount = Decimal("100")
