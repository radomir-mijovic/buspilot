from django.contrib import admin

from .models import Ride, RideDocument, RideDriverDispatch


@admin.register(Ride)
class RideAdmin(admin.ModelAdmin):
    list_display = ["id", "title", "company", "ride_type"]
    list_filter = ["title", "company__name"]

    fields = [
        "title",
        "description",
        "note",
        "is_all_day",
        "is_confirmed",
        "is_invoiced",
        "is_paid",
        "price",
        "expenses",
        "payment_type",
        "passengers_num",
        "ride_km",
        "ride_type",
        "company",
        "vehicles",
        "drivers",
        "guides",
        "agency",
        "start_time",
        "end_time",
        "start_date",
        "end_date",
        "start_location",
        "end_location",
        "confirmed_by",
    ]


@admin.register(RideDocument)
class RideDocumentAdmin(admin.ModelAdmin):
    list_display = ("id", "ride", "title")


@admin.register(RideDriverDispatch)
class RideDriverDispatchAdmin(admin.ModelAdmin):
    list_display = ("id", "ride", "driver")
