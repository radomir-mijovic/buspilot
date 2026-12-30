import datetime
from decimal import Decimal

import pytest
from django.urls import reverse

from auth.models import UserTypeChoices
from common.tests.fixtures import user  # noqa: F401
from company.tests.factories import CompanyFactory
from driver.tests.factories import DriverFactory

from ..models import PaymentPayedToAccount
from .factories import (
    PaymentDriverFactory,
    PaymentDriverReportFactory,
    PaymentPayedToAccountFactory,
)

LIST_URL = reverse("api_payment_list:payment_driver_report-list")

DEC_2026 = datetime.date(2026, 12, 10)
NOV_2026 = datetime.date(2026, 11, 10)
DEC_2025 = datetime.date(2025, 12, 10)


def detail_url(report_id: int, name: str = "detail") -> str:
    return reverse(f"api_payment_list:payment_driver_report-{name}", args=[report_id])


@pytest.mark.django_db
class TestPaymentDriverReportViewSet:
    @pytest.fixture(autouse=True)
    def setup(self, client, user):  # noqa: F811
        self.company = CompanyFactory()
        user.company = self.company
        user.user_type = UserTypeChoices.ADMIN
        user.save()
        client.force_login(user)

        self.client = client
        self.user = user

    def make_report(self, **kwargs):
        driver = DriverFactory(company=self.company)
        return PaymentDriverReportFactory(driver=driver, **kwargs)

    def get_row(self, report_id: int, params: dict | None = None) -> dict:
        response = self.client.get(LIST_URL, params or {})
        assert response.status_code == 200
        rows = {row["id"]: row for row in response.data}
        return rows[report_id]

    # --- totals -------------------------------------------------------------

    def test_list_returns_all_totals(self):
        report = self.make_report()
        PaymentDriverFactory(
            report=report, amount=Decimal("100.50"), down_payment=Decimal("20")
        )
        PaymentDriverFactory(
            report=report, amount=Decimal("200.25"), down_payment=Decimal("30.10")
        )
        PaymentDriverFactory(
            report=report, amount=Decimal("50"), down_payment=Decimal("0")
        )
        PaymentPayedToAccountFactory(report=report, amount=Decimal("150"))
        PaymentPayedToAccountFactory(report=report, amount=Decimal("49.90"))

        row = self.get_row(report.id)

        assert row["total_amount"] == "350.75"
        assert row["down_payment"] == "50.10"
        assert row["payed_to_driver"] == "199.90"
        assert row["total_payed_to_driver"] == "250.00"  # 50.10 + 199.90
        assert row["left_to_pay"] == "100.75"  # 350.75 - 250.00

    def test_totals_are_not_multiplied_by_the_other_relation(self):
        """3 payments x 2 payouts must not be counted as 6 joined rows."""
        report = self.make_report()
        for _ in range(3):
            PaymentDriverFactory(
                report=report, amount=Decimal("100"), down_payment=Decimal("10")
            )
        for _ in range(2):
            PaymentPayedToAccountFactory(report=report, amount=Decimal("40"))

        row = self.get_row(report.id)

        assert row["total_amount"] == "300.00"
        assert row["down_payment"] == "30.00"
        assert row["payed_to_driver"] == "80.00"
        assert row["total_payed_to_driver"] == "110.00"
        assert row["left_to_pay"] == "190.00"

    def test_report_without_payments_returns_zeros(self):
        report = self.make_report()

        row = self.get_row(report.id)

        for field in (
            "total_amount",
            "down_payment",
            "payed_to_driver",
            "total_payed_to_driver",
            "left_to_pay",
        ):
            assert row[field] == "0.00", field

    def test_only_payouts_gives_negative_left_to_pay(self):
        report = self.make_report()
        PaymentPayedToAccountFactory(report=report, amount=Decimal("120"))

        row = self.get_row(report.id)

        assert row["total_amount"] == "0.00"
        assert row["total_payed_to_driver"] == "120.00"
        assert row["left_to_pay"] == "-120.00"

    def test_totals_are_per_report(self):
        first = self.make_report()
        second = self.make_report()
        PaymentDriverFactory(report=first, amount=Decimal("100"))
        PaymentDriverFactory(report=second, amount=Decimal("700"))
        PaymentPayedToAccountFactory(report=second, amount=Decimal("300"))

        assert self.get_row(first.id)["total_amount"] == "100.00"
        assert self.get_row(first.id)["left_to_pay"] == "100.00"
        assert self.get_row(second.id)["total_amount"] == "700.00"
        assert self.get_row(second.id)["left_to_pay"] == "400.00"

    # --- year / month filter ------------------------------------------------

    def test_year_and_month_filter_both_relations(self):
        report = self.make_report()
        PaymentDriverFactory(
            report=report,
            date=DEC_2026,
            amount=Decimal("100"),
            down_payment=Decimal("10"),
        )
        PaymentDriverFactory(
            report=report,
            date=NOV_2026,
            amount=Decimal("1000"),
            down_payment=Decimal("500"),
        )
        PaymentDriverFactory(report=report, date=DEC_2025, amount=Decimal("5000"))
        PaymentPayedToAccountFactory(
            report=report, date=datetime.date(2026, 12, 1), amount=Decimal("40")
        )
        PaymentPayedToAccountFactory(
            report=report, date=datetime.date(2026, 11, 1), amount=Decimal("999")
        )

        row = self.get_row(report.id, {"year": 2026, "month": 12})

        assert row["total_amount"] == "100.00"
        assert row["down_payment"] == "10.00"
        assert row["payed_to_driver"] == "40.00"
        assert row["total_payed_to_driver"] == "50.00"
        assert row["left_to_pay"] == "50.00"

    def test_year_filter_only(self):
        report = self.make_report()
        PaymentDriverFactory(report=report, date=DEC_2026, amount=Decimal("100"))
        PaymentDriverFactory(report=report, date=NOV_2026, amount=Decimal("200"))
        PaymentDriverFactory(report=report, date=DEC_2025, amount=Decimal("5000"))

        row = self.get_row(report.id, {"year": 2026})

        assert row["total_amount"] == "300.00"

    def test_filter_with_no_payments_in_period_keeps_report_with_zeros(self):
        report = self.make_report()
        PaymentDriverFactory(report=report, date=NOV_2026, amount=Decimal("100"))

        row = self.get_row(report.id, {"year": 2026, "month": 12})

        assert row["total_amount"] == "0.00"
        assert row["left_to_pay"] == "0.00"

    # --- access -------------------------------------------------------------

    def test_list_excludes_other_company_reports(self):
        own = self.make_report()
        other = PaymentDriverReportFactory(
            driver=DriverFactory(company=CompanyFactory())
        )

        response = self.client.get(LIST_URL)

        ids = [row["id"] for row in response.data]
        assert own.id in ids
        assert other.id not in ids

    def test_retrieve_other_company_report_is_404(self):
        other = PaymentDriverReportFactory(
            driver=DriverFactory(company=CompanyFactory())
        )

        response = self.client.get(detail_url(other.id))

        assert response.status_code == 404

    def test_driver_user_is_forbidden(self):
        self.user.user_type = UserTypeChoices.DRIVER
        self.user.save()

        response = self.client.get(LIST_URL)

        assert response.status_code == 403

    def test_anonymous_user_is_rejected(self):
        self.client.logout()

        response = self.client.get(LIST_URL)

        assert response.status_code in (401, 403)

    # --- detail / actions ---------------------------------------------------

    def test_retrieve_returns_payments(self):
        report = self.make_report()
        payment = PaymentDriverFactory(report=report)

        response = self.client.get(detail_url(report.id))

        assert response.status_code == 200
        assert [p["id"] for p in response.data["payments_driver"]] == [payment.id]

    def test_driver_payments_action_returns_only_this_report(self):
        report = self.make_report()
        payment = PaymentDriverFactory(report=report)
        PaymentDriverFactory(report=self.make_report())

        response = self.client.get(detail_url(report.id, "driver-payments"))

        assert response.status_code == 200
        assert [p["id"] for p in response.data] == [payment.id]

    def test_payed_to_account_create_then_update_same_month(self):
        report = self.make_report()
        url = detail_url(report.id, "payed-to-account-create") + "?year=2026&month=12"

        first = self.client.post(url, {"amount": "150"})
        second = self.client.post(url, {"amount": "175.50"})

        assert first.status_code == 200
        assert second.status_code == 200
        payouts = PaymentPayedToAccount.objects.filter(report=report)
        assert payouts.count() == 1
        assert payouts.get().amount == Decimal("175.50")
        assert payouts.get().date == datetime.date(2026, 12, 1)
        assert (
            self.get_row(report.id, {"year": 2026, "month": 12})["payed_to_driver"]
            == "175.50"
        )

    def test_payed_to_account_create_without_period_creates_nothing(self):
        report = self.make_report()

        response = self.client.post(
            detail_url(report.id, "payed-to-account-create"), {"amount": "150"}
        )

        assert "error" in response.data
        assert not PaymentPayedToAccount.objects.filter(report=report).exists()
