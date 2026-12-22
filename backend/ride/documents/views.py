from typing import Any

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import models
from django.forms.models import BaseModelForm
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.utils.translation import gettext_lazy as _
from django.views import generic

from auth.decorators import admin_permission_required
from company.mixins import CompanyRequestMixin
from ride.models import Ride, RideDocument

from .forms import RideDocumentUploadForm


@method_decorator(
    admin_permission_required,
    name="dispatch",
)
class RideDocumentUploadView(
    LoginRequiredMixin,
    CompanyRequestMixin,
    generic.CreateView,
):
    model = RideDocument
    form_class = RideDocumentUploadForm
    template_name = "../templates/ride-details.html"

    def form_valid(self, form):
        form.instance.ride = self.ride
        form.instance.company = self.company
        form.save()
        messages.success(self.request, _("File successfully added."))
        return redirect("ride:ride_list")

    def form_invalid(self, form: BaseModelForm) -> HttpResponse:
        for error in form.errors.values():
            messages.error(self.request, error.as_text())
        return redirect("ride:ride_details", pk=self.ride_pk)

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["ride"] = self.ride
        context["document_form"] = RideDocumentUploadForm()
        return context

    @property
    def ride_pk(self) -> int | None:
        return self.kwargs.get("ride_pk")

    @property
    def ride(self):
        return get_object_or_404(Ride, pk=self.ride_pk, company=self.company)


@method_decorator(
    admin_permission_required,
    name="dispatch",
)
class RideDocumentDeleteView(
    LoginRequiredMixin,
    CompanyRequestMixin,
    generic.DeleteView,
):
    model = RideDocument
    success_url = reverse_lazy("ride:ride_list")

    def get_queryset(self) -> models.QuerySet[Any]:
        return RideDocument.objects.filter(
            ride__company=self.company,
        )

    def get(
        self,
        request: HttpRequest,
        *args: Any,
        **kwargs: Any,
    ) -> HttpResponse:
        return self.delete(request, *args, **kwargs)
