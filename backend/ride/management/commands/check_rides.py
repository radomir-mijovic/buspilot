from datetime import timedelta
from typing import Any

from django.core.management.base import BaseCommand
from django.utils import timezone

from ride.models import Ride
from telegram import bot


class Command(BaseCommand):
    help = "Check scheduled rides"

    def handle(self, *args: Any, **options: Any) -> str | None:
        today = timezone.localdate()
        rides = Ride.objects.filter(
            start_date=today + timedelta(days=3), alert_enabled=True
        )
        if rides.exists():
            for ride in rides:
                bot.send_telegram_message(
                    _type="Alert",
                    msg=f"⚠️ Ride comming in 3 days ⚠️\n{ride.description}",
                )
