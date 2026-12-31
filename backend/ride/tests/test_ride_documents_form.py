import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone
from django.utils.datastructures import MultiValueDict

from common.tests.fixtures import user  # noqa: F401, F811
from company.tests.factories import CompanyFactory
from ride.forms import RideForm
from ride.models import RideDocument

from .factories import RideFactory


def make_file(
    name: str = "lista.pdf", content: bytes = b"%PDF-1.4 test"
) -> SimpleUploadedFile:
    return SimpleUploadedFile(name, content, content_type="application/octet-stream")


def ride_data() -> dict:
    return {
        "title": "Ride with documents",
        "description": "Description",
        "ride_type": 2,
        "start_date": timezone.now().date(),
    }


@pytest.fixture(autouse=True)
def media_root(settings, tmp_path):
    """Keep uploaded test files out of the real media folder."""
    settings.MEDIA_ROOT = tmp_path


@pytest.mark.django_db
class TestRideFormDocuments:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.company = CompanyFactory()

    def test_no_files_gives_empty_list(self):
        form = RideForm(data=ride_data(), company=self.company)

        assert form.is_valid(), form.errors
        assert form.cleaned_data["documents"] == []

    def test_single_file(self):
        form = RideForm(
            data=ride_data(),
            files=MultiValueDict({"documents": [make_file()]}),
            company=self.company,
        )

        assert form.is_valid(), form.errors
        assert [f.name for f in form.cleaned_data["documents"]] == ["lista.pdf"]

    def test_multiple_files(self):
        form = RideForm(
            data=ride_data(),
            files=MultiValueDict(
                {"documents": [make_file("lista.pdf"), make_file("tabla.png")]}
            ),
            company=self.company,
        )

        assert form.is_valid(), form.errors
        assert [f.name for f in form.cleaned_data["documents"]] == [
            "lista.pdf",
            "tabla.png",
        ]

    def test_invalid_extension_rejected(self):
        form = RideForm(
            data=ride_data(),
            files=MultiValueDict(
                {"documents": [make_file("lista.pdf"), make_file("virus.exe")]}
            ),
            company=self.company,
        )

        assert not form.is_valid()
        assert "documents" in form.errors


@pytest.mark.django_db
class TestRideViewsDocuments:
    @pytest.fixture(autouse=True)
    def setup(self, client, user):  # noqa: F811
        self.company = CompanyFactory()
        user.company = self.company
        user.save()
        client.force_login(user)
        self.client = client
        self.ride = RideFactory(company=self.company)
        self.create_url = reverse("ride:ride_create")
        self.update_url = reverse("ride:ride_update", kwargs={"pk": self.ride.pk})

    def test_create_saves_all_documents(self):
        response = self.client.post(
            self.create_url,
            {**ride_data(), "documents": [make_file("a.pdf"), make_file("b.jpg")]},
        )

        assert response.status_code == 302
        ride = self.company.rides.get(title="Ride with documents")
        documents = RideDocument.objects.filter(ride=ride)
        assert documents.count() == 2
        assert all(doc.company == self.company for doc in documents)
        assert sorted(doc.filename for doc in documents) == ["a.pdf", "b.jpg"]

    def test_create_without_documents(self):
        response = self.client.post(self.create_url, ride_data())

        assert response.status_code == 302
        ride = self.company.rides.get(title="Ride with documents")
        assert not ride.documents.exists()

    def test_create_with_invalid_file_saves_nothing(self):
        response = self.client.post(
            self.create_url,
            {**ride_data(), "documents": [make_file("a.pdf"), make_file("b.exe")]},
        )

        assert response.status_code == 200
        assert not self.company.rides.filter(title="Ride with documents").exists()
        assert not RideDocument.objects.exists()

    def test_update_adds_documents_and_keeps_existing(self):
        RideDocument.objects.create(
            ride=self.ride, company=self.company, file=make_file("old.pdf")
        )

        response = self.client.post(
            self.update_url,
            {**ride_data(), "documents": [make_file("new.pdf")]},
        )

        assert response.status_code == 302
        assert sorted(doc.filename for doc in self.ride.documents.all()) == [
            "new.pdf",
            "old.pdf",
        ]

    def test_update_without_documents_adds_none(self):
        response = self.client.post(self.update_url, ride_data())

        assert response.status_code == 302
        assert not self.ride.documents.exists()

    def test_cant_add_documents_to_other_company_ride(self):
        other_ride = RideFactory(company=CompanyFactory())

        response = self.client.post(
            reverse("ride:ride_update", kwargs={"pk": other_ride.pk}),
            {**ride_data(), "documents": [make_file("a.pdf")]},
        )

        assert response.status_code == 404
        assert not other_ride.documents.exists()
