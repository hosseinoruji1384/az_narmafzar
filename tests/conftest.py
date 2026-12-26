import pytest
from models import PropertyListing, ClientProfile, PropertyType, ListingType, PropertyStatus

@pytest.fixture
def residential_condo():
    return PropertyListing(
        reference_code="CONDO-501",
        address="104 Ocean Drive",
        property_type=PropertyType.RESIDENTIAL,
        listing_type=ListingType.FOR_SALE,
        asking_price=300000.0,
        reserve_minimum_price=280000.0,
        status=PropertyStatus.AVAILABLE
    )

@pytest.fixture
def commercial_office():
    return PropertyListing(
        reference_code="OFFICE-10",
        address="Business Bay Tower",
        property_type=PropertyType.COMMERCIAL,
        listing_type=ListingType.FOR_SALE,
        asking_price=1000000.0,
        reserve_minimum_price=900000.0,
        status=PropertyStatus.AVAILABLE
    )

@pytest.fixture
def verified_buyer():
    return ClientProfile(
        full_name="Jonathan Archer",
        phone_number="555-0144",
        max_budget=350000.0,
        is_financially_preapproved=True
    )
