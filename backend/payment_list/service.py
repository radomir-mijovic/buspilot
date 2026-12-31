from driver.models import Driver
from payment_list.models import PaymentDriverReport


def generate_empty_payment_report(driver: Driver) -> None:
    PaymentDriverReport.objects.get_or_create(driver=driver)
