import re

from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from common.models import (
    VALID_FILE_EXTENSIONS,
    DateSlot,
    DocumentAbstract,
    LocationSlot,
    TimeSlot,
)

from . import constants, managers

DRIVER_BLOCK_RE = re.compile(r"\[vozac:(\d+)\][^\n]*\n?(.*?)\[/vozac\]", re.S)


class RideTypeChoices(models.IntegerChoices):
    LINE = constants.LINE, _("Line")
    TRANSFER = constants.TRANSFER, _("Transfer")
    EXCURSION = constants.EXCURSION, _("Excursion")
    ROUND_TOUR = constants.ROUND_TOUR, _("Round Tour")
    NOT_SET = constants.UKNOWN, _("Not set")


class PaymentType(models.IntegerChoices):
    CASH = constants.CASH, _("Cash")
    INVOICE = constants.INVOICE, _("Invoice")


class RideQueryManager(models.Model):
    rides = managers.RideDateManager()
    lines = managers.RideLineManager()
    transfers = managers.RideTransferManager()
    excursions = managers.RideExcursionManager()
    round_tours = managers.RideRoundTourManager()

    class Meta:
        abstract = True


class RideManyToManyManager(models.Model):
    drivers = models.ManyToManyField(
        "driver.Driver",
        blank=True,
        related_name="drivers_rides",
    )
    guides = models.ManyToManyField(
        "guide.Guide",
        blank=True,
        related_name="guides_rides",
    )
    vehicles = models.ManyToManyField(
        "vehicle.Vehicle",
        blank=True,
        related_name="vehicles_rides",
    )

    class Meta:
        abstract = True


class Ride(
    DateSlot,
    LocationSlot,
    TimeSlot,
    RideManyToManyManager,
    RideQueryManager,
):
    alert_enabled = models.BooleanField(default=False)
    agency = models.ForeignKey(
        "agency.Agency",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
        related_name="rides",
    )
    agency_char = models.CharField(max_length=200, blank=True)
    bus_type = models.CharField(max_length=100, blank=True)
    confirmed_by = models.ManyToManyField(
        "driver.Driver",
        blank=True,
        related_name="confirmed_rides",
    )
    company = models.ForeignKey(
        "company.Company",
        on_delete=models.CASCADE,
        related_name="rides",
    )
    description = models.TextField(blank=True)
    dispatch_sheet = models.TextField(blank=True)
    driver_report = models.BooleanField(default=False)
    is_all_day = models.BooleanField(default=False)
    is_confirmed = models.BooleanField(default=False)
    is_invoiced = models.BooleanField(default=False)
    is_paid = models.BooleanField(default=False)
    expenses = models.DecimalField(
        blank=True, decimal_places=2, max_digits=8, default=0
    )
    note = models.TextField(blank=True)
    payment_type = models.PositiveSmallIntegerField(
        choices=PaymentType, blank=True, default=200
    )
    passengers_num = models.CharField(max_length=100, blank=True)
    price = models.CharField(max_length=100, blank=True)
    ride_type = models.PositiveSmallIntegerField(
        choices=RideTypeChoices,
        default=RideTypeChoices.NOT_SET,
        blank=True,
    )
    ride_km = models.CharField(max_length=100, blank=True)
    title = models.CharField(max_length=255, blank=True)
    water_required = models.BooleanField(default=False)

    objects = models.Manager()

    def __str__(self) -> str:
        return self.title

    class Meta:
        verbose_name_plural = "Ride"

    def save(self, **kwargs) -> None:
        ride = super().save(**kwargs)
        self._process_dispatch_parts()
        return ride

    def _process_dispatch_parts(self) -> None:
        text = self.dispatch_sheet.replace("\r\n", "\n")
        self.driver_dispatch.all().delete()
        for driver_id, body in DRIVER_BLOCK_RE.findall(text):
            if driver_id in self._valid_drivers_ids():
                self.driver_dispatch.create(
                    body=body,
                    ride=self,
                    driver_id=driver_id,
                )

    def _valid_drivers_ids(self) -> models.QuerySet:
        return self.drivers.values_list("pk", flat=True)


class RideDriverDispatch(models.Model):
    body = models.TextField()
    ride = models.ForeignKey(
        Ride,
        on_delete=models.CASCADE,
        related_name="driver_dispatch",
    )
    driver = models.ForeignKey(
        "driver.Driver",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ride_dispatch",
    )


class RideDocument(DocumentAbstract):
    file = models.FileField(
        upload_to="rides/documents",
        validators=[
            FileExtensionValidator(
                allowed_extensions=VALID_FILE_EXTENSIONS,
            )
        ],
    )
    ride = models.ForeignKey(
        Ride,
        on_delete=models.CASCADE,
        blank=True,
        related_name="documents",
    )
