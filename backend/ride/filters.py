from django import forms
from django.utils.formats import date_format

from agency.models import Agency


class RideFilterForm(forms.Form):
    def __init__(self, *args, **kwargs) -> None:
        company = kwargs.pop("company")
        months = kwargs.pop("months")
        super().__init__(*args, **kwargs)
        self.fields["agency"].queryset = self.fields["agency"].queryset.filter(
            company=company
        )
        self.fields["month"].choices = [("", "Svi mjeseci")] + [
            (f"{m:%Y-%m}", date_format(m, "F Y")) for m in months
        ]

    q = forms.CharField(
        required=False,
        label="Search",
        widget=forms.TextInput(
            attrs={
                "class": "bp-input",
                "id": "filter-q",
                "placeholder": "Pretrazi vožnje...",
                "autocomplete": "off",
            }
        ),
    )
    agency = forms.ModelChoiceField(
        queryset=Agency.objects.all(),
        required=False,
        label="Agencija",
        empty_label="Sve agencije",
        widget=forms.Select(
            attrs={"class": "bp-input bp-select", "id": "filter-agency"}
        ),
    )
    day = forms.DateField(
        required=False,
        label="Dan",
        widget=forms.DateInput(
            attrs={
                "class": "bp-input bp-date col-md-1",
                "id": "filter-day",
                "type": "date",
            },
            format="%Y-%m-%d",
        ),
    )
    month = forms.ChoiceField(
        required=False,
        label="Mjesec",
        widget=forms.Select(
            attrs={"class": "bp-input bp-select", "id": "filter-month"}
        ),
    )
    is_paid = forms.BooleanField(
        required=False,
        label="Plaćeno",
        widget=forms.CheckboxInput(
            attrs={
                "class": "form-check-input",
                "id": "filter-is-paid",
                "role": "switch",
            }
        ),
    )
    not_paid = forms.BooleanField(
        required=False,
        label="Neplaćeno",
        widget=forms.CheckboxInput(
            attrs={
                "class": "form-check-input",
                "id": "filter-not-paid",
                "role": "switch",
            }
        ),
    )
    is_invoiced = forms.BooleanField(
        required=False,
        label="Fakturisano",
        widget=forms.CheckboxInput(
            attrs={
                "class": "form-check-input",
                "id": "filter-is-invoiced",
                "role": "switch",
            }
        ),
    )
