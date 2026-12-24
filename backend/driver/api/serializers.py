from django.utils import timezone
from rest_framework import serializers

from guide.api.serializers import GuideSerializer
from ride.models import Ride

from ..models import Driver, DriverDocument


class DriverDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Driver
        fields = [
            "id",
            "first_name",
            "last_name",
        ]


class ExpiringDocumentsSerializer(serializers.ModelSerializer):
    related_object = serializers.SlugRelatedField(
        slug_field="last_name", read_only=True, source="driver"
    )

    class Meta:
        model = DriverDocument
        fields = [
            "id",
            "document_type",
            "days_to_expire",
            "title",
            "related_object",
        ]


class DriverRidesSerializer(serializers.ModelSerializer):
    agency = serializers.SlugRelatedField(
        slug_field="name",
        read_only=True,
    )
    ride_type = serializers.SerializerMethodField()
    start_date = serializers.DateField(format="%d.%m.%y")
    start_time = serializers.TimeField(format="%H:%M")
    is_confirmed = serializers.SerializerMethodField()
    guides = GuideSerializer(read_only=True, many=True)
    driver_dispatchs = serializers.SerializerMethodField()

    def get_is_confirmed(self, obj):
        driver = self.context["request"].user
        return driver in obj.confirmed_by.all()

    def get_ride_type(self, obj):
        return obj.get_ride_type_display()

    def get_driver_dispatchs(self, obj):
        driver = self.context["request"].user
        dispatchs = obj.driver_dispatch.filter(driver=driver)
        dispatch_body = [d.body for d in dispatchs]
        return dispatch_body

    class Meta:
        model = Ride
        fields = [
            "id",
            "agency",
            "dispatch_sheet",
            "driver_dispatchs",
            "is_confirmed",
            "start_date",
            "start_time",
            "start_location",
            "title",
            "ride_type",
            "guides",
        ]


class GetRideSerializer(serializers.Serializer):
    ride_id = serializers.IntegerField(required=True)


class PassRideSerializer(serializers.ModelSerializer):
    agency = serializers.SlugRelatedField(
        slug_field="name",
        read_only=True,
    )
    ride_type = serializers.SerializerMethodField()
    start_date = serializers.DateField(format="%d.%m.%y")
    in_progress = serializers.SerializerMethodField()

    def get_in_progress(self, obj):
        return obj.end_date >= timezone.now().date()

    class Meta:
        model = Ride
        fields = [
            "id",
            "agency",
            "in_progress",
            "start_date",
            "title",
            "ride_type",
        ]

    def get_ride_type(self, obj):
        return obj.get_ride_type_display()
