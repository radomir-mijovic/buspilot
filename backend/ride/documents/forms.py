from django import forms
from django.forms import ModelForm
from django.utils.translation import gettext_lazy as _

from ..models import RideDocument


class RideDocumentUploadForm(ModelForm):
    class Meta:
        model = RideDocument
        fields = [
            "title",
            "document_type",
            "file",
        ]
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "id": "doc-title",
                    "required": "true",
                    "placeholder": _("npr. Lista putnika, Tabla"),
                }
            ),
            "document_type": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "id": "doc-type",
                    "placeholder": _("npr. Ugovor o radu"),
                }
            ),
            "file": forms.FileInput(
                attrs={
                    "class": "form-control",
                    "id": "doc-file",
                    "required": "true",
                    "type": "file",
                }
            ),
        }
