from django import forms
from django.core.validators import FileExtensionValidator

from common.forms import MultipleFileField
from common.models import VALID_FILE_EXTENSIONS

from .models import Ride


class RideForm(forms.ModelForm):
    documents = MultipleFileField(
        required=False,
        validators=[FileExtensionValidator(allowed_extensions=VALID_FILE_EXTENSIONS)],
    )

    def __init__(self, *args, **kwargs) -> None:
        company = kwargs.pop("company", None)
        super().__init__(*args, **kwargs)

        for field in ["vehicles", "drivers", "guides", "agency"]:
            self.fields[field].queryset = self.fields[field].queryset.filter(
                company=company,
            )

    class Meta:
        model = Ride
        fields = "__all__"
        exclude = ["company"]

        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "id": "title",
                    "placeholder": "Unesite naziv vožnje",
                }
            ),
            "agency_char": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "id": "agency_char",
                    "placeholder": "Unesite naziv agencije",
                }
            ),
            "start_location": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "id": "start_location",
                    "placeholder": "Npr: Podgorica",
                }
            ),
            "end_location": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "id": "end_location",
                    "placeholder": "Npr: Budva",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "id": "description",
                    "rows": 8,
                    "placeholder": "Unesite opis vožnje...",
                }
            ),
            "note": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "id": "note",
                    "rows": 6,
                    "placeholder": "Unesite note",
                }
            ),
            "ride_type": forms.Select(
                attrs={
                    "class": "form-select",
                    "id": "FormInputState",
                    "data-choices": "",
                    "data-choices-sorting": "true",
                }
            ),
            "start_time": forms.TimeInput(
                attrs={
                    "class": "form-control",
                    "type": "time",
                    "step": "60",
                    "id": "start_time",
                    "placeholder": "HH:MM",
                }
            ),
            "end_time": forms.TimeInput(
                attrs={
                    "class": "form-control",
                    "type": "time",
                    "step": "60",
                    "id": "end_time",
                    "placeholder": "HH:MM",
                }
            ),
            "start_date": forms.DateInput(
                format="%Y-%m-%d",
                attrs={
                    "class": "form-control",
                    "id": "start_date",
                    "placeholder": "DD/MM/YYYY",
                    "required": "true",
                    "autocomplete": "off",
                },
            ),
            "end_date": forms.DateInput(
                format="%Y-%m-%d",
                attrs={
                    "class": "form-control",
                    "id": "end_date",
                    "placeholder": "DD/MM/YYYY",
                    "autocomplete": "off",
                },
            ),
            "is_invoiced": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                    "id": "is_invoiced",
                    "role": "switch",
                }
            ),
            "is_paid": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                    "id": "is_paid",
                    "role": "switch",
                }
            ),
            "driver_report": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                    "id": "driver_report",
                    "role": "switch",
                }
            ),
            "alert_enabled": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                    "id": "alert_enabled",
                    "role": "switch",
                }
            ),
            "water_required": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                    "id": "water_required",
                    "role": "switch",
                }
            ),
            "expenses": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "id": "expenses",
                    "placeholder": "Npr: Podgorica",
                }
            ),
            "price": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "id": "price",
                    "placeholder": "100, 200, 300 ...",
                }
            ),
            "payment_type": forms.Select(
                attrs={
                    "class": "form-select",
                },
            ),
            "bus_type": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "id": "bus_type",
                    "placeholder": "Unesite vrstu autobusa",
                }
            ),
            "ride_km": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "id": "ride_km",
                    "placeholder": "Dogovoreni km",
                }
            ),
            "passengers_num": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "id": "passengers_num",
                    "placeholder": "50",
                }
            ),
            "vehicles": forms.SelectMultiple(
                attrs={
                    "class": "form-select",
                },
            ),
            "drivers": forms.SelectMultiple(
                attrs={
                    "class": "form-select",
                },
            ),
            "guides": forms.SelectMultiple(
                attrs={
                    "class": "form-select",
                },
            ),
            "agency": forms.Select(
                attrs={
                    "class": "form-select",
                },
            ),
            "dispatch_sheet": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "id": "description",
                    "rows": 15,
                    "placeholder": "Unesite opis vožnje...",
                }
            ),
        }


class RideCalendarVehicleForm(forms.ModelForm):
    def __init__(self, *args, **kwargs) -> None:
        company = kwargs.pop("company", None)
        super().__init__(*args, **kwargs)

        for field in ["drivers", "guides", "agency"]:
            self.fields[field].queryset = self.fields[field].queryset.filter(
                company=company,
            )

    class Meta:
        model = Ride
        fields = "__all__"
        exclude = ["company"]

        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "id": "title",
                    "placeholder": "Unesite naziv vožnje",
                }
            ),
            "start_location": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "id": "start_location",
                    "placeholder": "Npr: Podgorica",
                }
            ),
            "end_location": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "id": "end_location",
                    "placeholder": "Npr: Budva",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "id": "description",
                    "rows": 3,
                    "placeholder": "Unesite opis vožnje...",
                }
            ),
            "ride_type": forms.Select(
                attrs={
                    "class": "form-select",
                    "id": "FormInputState",
                    "data-choices": "",
                    "data-choices-sorting": "true",
                    "required": "true",
                }
            ),
            "start_time": forms.TimeInput(
                attrs={
                    "class": "form-control",
                    "type": "time",
                    "step": "60",
                    "id": "start_time",
                    "placeholder": "HH:MM",
                }
            ),
            "end_time": forms.TimeInput(
                attrs={
                    "class": "form-control",
                    "type": "time",
                    "step": "60",
                    "id": "end_time",
                    "placeholder": "HH:MM",
                }
            ),
            "start_date": forms.DateInput(
                format="%d/%m/%Y",
                attrs={
                    "class": "form-control",
                    "id": "start_date",
                    "placeholder": "DD/MM/YYYY",
                    "required": "true",
                    "autocomplete": "off",
                },
            ),
            "end_date": forms.DateInput(
                format="%d/%m/%Y",
                attrs={
                    "class": "form-control",
                    "id": "end_date",
                    "placeholder": "DD/MM/YYYY",
                    "required": "true",
                    "autocomplete": "off",
                },
            ),
            "is_all_day": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                    "id": "is_all_day",
                    "role": "switch",
                }
            ),
            "drivers": forms.SelectMultiple(
                attrs={
                    "class": "form-select",
                },
            ),
            "guides": forms.SelectMultiple(
                attrs={
                    "class": "form-select",
                },
            ),
            "agency": forms.Select(
                attrs={
                    "class": "form-select",
                },
            ),
        }


class RideDateSearchForm(forms.ModelForm):
    class Meta:
        model = Ride
        fields = ["start_date"]

        widgets = {
            "start_date": forms.DateInput(
                format="%d/%m/%Y",
                attrs={
                    "class": "form-control",
                    "id": "start_date",
                    "placeholder": "DD/MM/YYYY",
                    "required": "true",
                    "autocomplete": "off",
                },
            ),
        }


class RideConfirmForm(forms.ModelForm):
    class Meta:
        model = Ride
        fields = ["is_confirmed"]
