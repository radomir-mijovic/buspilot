import pytest
from django.urls import reverse

from auth.models import User, UserTypeChoices
from common.tests.fixtures import user  # noqa: F401
from company.tests.factories import CompanyFactory
from driver.models import Driver
from driver.tests.factories import DriverFactory

from ..models import PaymentDriverReport
from ..service import generate_empty_payment_report


@pytest.mark.django_db
class TestGenerateEmptyPaymentReport:
    def test_creates_empty_report_for_driver(self):
        driver = DriverFactory()
        # the signal already made one; remove it to test the function on its own
        PaymentDriverReport.objects.filter(driver=driver).delete()

        generate_empty_payment_report(driver)

        report = PaymentDriverReport.objects.get(driver=driver)
        assert report.note == ""
        assert not report.payments_driver.exists()
        assert not report.payed_to_account.exists()


@pytest.mark.django_db
class TestDriverCreatedSignal:
    def test_new_driver_gets_exactly_one_report(self):
        driver = DriverFactory()

        assert PaymentDriverReport.objects.filter(driver=driver).count() == 1

    def test_saving_existing_driver_does_not_add_report(self):
        driver = DriverFactory()

        driver.first_name = "Changed"
        driver.save()

        assert PaymentDriverReport.objects.filter(driver=driver).count() == 1

    def test_non_driver_user_gets_no_report(self):
        admin = User.objects.create_user(username="admin", password="x")

        assert not PaymentDriverReport.objects.filter(driver_id=admin.pk).exists()

    def test_deleting_driver_deletes_report(self):
        driver = DriverFactory()

        driver.delete()

        assert not PaymentDriverReport.objects.filter(driver_id=driver.pk).exists()

    def test_driver_created_through_admin_view_gets_report(
        self, client, user  # noqa: F811
    ):
        company = CompanyFactory()
        user.company = company
        user.user_type = UserTypeChoices.ADMIN
        user.save()
        client.force_login(user)

        client.post(
            reverse("driver:drivers_create"),
            {"first_name": "John", "last_name": "Doe", "email": "john@example.com"},
        )

        driver = Driver.objects.get(company=company, first_name="John")
        assert PaymentDriverReport.objects.filter(driver=driver).count() == 1

    def test_new_driver_appears_in_report_list_with_zeros(
        self, client, user  # noqa: F811
    ):
        company = CompanyFactory()
        user.company = company
        user.save()
        client.force_login(user)
        driver = DriverFactory(company=company)

        response = client.get(reverse("api_payment_list:payment_driver_report-list"))

        row = next(r for r in response.data if r["driver"]["id"] == driver.id)
        assert row["total_amount"] == "0.00"
        assert row["left_to_pay"] == "0.00"
