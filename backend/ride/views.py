from typing import Any

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import models
from django.db.models import Q
from django.forms import BaseModelForm, Form, ModelForm
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.utils.translation import gettext_lazy as _
from django.views import generic

from auth.decorators import admin_permission_required
from company.mixins import CompanyRequestMixin, SetCompanyInKwargsMixin
from ride.documents.forms import RideDocumentUploadForm
from ride.filters import RideFilterForm
from ride.services import save_ride_documents

from .forms import RideConfirmForm, RideForm
from .mixins import RideQueryFilterMixin, RidesCountMixin
from .models import Ride


@method_decorator(
    admin_permission_required,
    name="dispatch",
)
class RideListView(
    LoginRequiredMixin,
    RidesCountMixin,
    CompanyRequestMixin,
    generic.ListView,
):
    template_name = "all-rides.html"
    model = Ride
    context_object_name = "rides"

    def get_queryset(self) -> models.query.QuerySet[Any]:
        qs = (
            Ride.rides.from_today_and_on()
            .filter(
                company=self.company,
            )
            .select_related("agency")
            .prefetch_related("documents")
        )
        months = qs.dates("start_date", "month", order="ASC")

        self.filter_form: Form = RideFilterForm(
            self.request.GET or None,
            company=self.company,
            months=months,
        )

        if self.filter_form.is_valid():
            qs = self.filter_queryset(qs)

        return qs

    def filter_queryset(self, qs: models.QuerySet):
        data = self.filter_form.cleaned_data
        if q := data.get("q", ""):
            qs = qs.filter(Q(description__icontains=q) | Q(agency_char__icontains=q))

        if agency := data.get("agency"):
            qs = qs.filter(agency=agency)

        if day := data.get("day"):
            qs = qs.filter(start_date=day)

        elif month := data.get("month"):
            year, month = map(int, month.split("-"))
            qs = qs.filter(start_date__year=year, start_date__month=month)

        if data.get("is_paid") and not data.get("not_paid"):
            qs = qs.filter(is_paid=True)

        if data.get("not_paid") and not data.get("is_paid"):
            qs = qs.filter(is_paid=False)

        if data.get("is_invoiced"):
            qs = qs.filter(is_invoiced=True)

        return qs

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)

        context["count_all"] = self.count_all(self.company)
        context["transfers_count"] = self.transfers_count(self.company)
        context["excursions_count"] = self.excursions_count(self.company)
        context["lines_count"] = self.lines_count(self.company)
        context["round_tours_count"] = self.round_tours_count(self.company)
        context["filter_form"] = self.filter_form
        context["document_form"] = RideDocumentUploadForm()

        return context


@method_decorator(
    admin_permission_required,
    name="dispatch",
)
class RideCreateView(
    LoginRequiredMixin,
    SetCompanyInKwargsMixin,
    generic.CreateView,
):
    template_name = "create-ride.html"
    form_class = RideForm
    model = Ride

    def form_valid(self, form: BaseModelForm) -> HttpResponse:
        form.instance.company = self.company
        ride = form.save()
        save_ride_documents(
            ride=ride,
            company=self.company,
            files=form.cleaned_data["documents"],
        )
        return redirect("ride:ride_list")

    def form_invalid(self, form: ModelForm) -> HttpResponse:
        return super().form_invalid(form)


@method_decorator(
    admin_permission_required,
    name="dispatch",
)
class RideUpdateView(
    LoginRequiredMixin,
    RideQueryFilterMixin,
    SetCompanyInKwargsMixin,
    generic.UpdateView,
):
    template_name = "update-ride.html"
    form_class = RideForm
    model = Ride
    context_object_name = "ride"
    success_url = reverse_lazy("ride:ride_list")

    def form_valid(self, form: BaseModelForm) -> HttpResponse:
        ride = form.save()
        save_ride_documents(
            ride=ride,
            company=self.company,
            files=form.cleaned_data["documents"],
        )
        return redirect("ride:ride_list")

    def form_invalid(self, form: ModelForm) -> HttpResponse:
        messages.error(self.request, form.errors.as_json())
        return super().form_invalid(form)


@method_decorator(
    admin_permission_required,
    name="dispatch",
)
class RideDeleteView(
    LoginRequiredMixin,
    RideQueryFilterMixin,
    generic.DeleteView,
):
    model = Ride
    success_url = reverse_lazy("ride:ride_list")

    def post(
        self,
        request: HttpRequest,
        *args: Any,
        **kwargs: Any,
    ) -> HttpResponse:
        instance = self.get_object()
        instance.delete()

        if request.headers.get("HX-Request"):
            return HttpResponse(status=200)

        return redirect("ride:ride_list")


class RideConfirmView(
    LoginRequiredMixin,
    RideQueryFilterMixin,
    generic.UpdateView,
):
    form_class = RideConfirmForm
    model = Ride
    success_url = reverse_lazy("driver:driver_rides")

    def form_valid(self, form: BaseModelForm) -> HttpResponse:
        if self.request.POST.get("is_confirmed") == "True":
            form.instance.confirmed_by.add(self.request.user.pk)
            messages.success(self.request, _("Ride confirmed successfully"))
        else:
            form.instance.confirmed_by.remove(self.request.user.pk)
            messages.warning(self.request, _("Ride canceled successfully"))

        form.save()
        return redirect("driver:driver_rides")
