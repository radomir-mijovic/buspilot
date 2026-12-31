from company.models import Company
from ride.models import Ride, RideDocument


def save_ride_documents(ride: Ride, company: Company, files: list) -> None:
    for file in files:
        RideDocument.objects.create(ride=ride, company=company, file=file)
