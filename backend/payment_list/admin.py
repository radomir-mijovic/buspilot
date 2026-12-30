from django.contrib import admin

from payment_list.models import PaymentDriverReport, PaymentPayedToAccount


@admin.register(PaymentDriverReport)
class PaymentDriverReportAdmin(admin.ModelAdmin):
    list_display = ("id", "driver")


@admin.register(PaymentPayedToAccount)
class PaymentPayedToAccountAdmin(admin.ModelAdmin):
    list_display = ["id", "amount", "report"]
