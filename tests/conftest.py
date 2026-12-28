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

@pytest.fixture
def managed_listings():
    listings = [
        PropertyListing(
            reference_code="VILLA-201",
            address="12 Palm Boulevard",
            property_type=PropertyType.RESIDENTIAL,
            listing_type=ListingType.FOR_SALE,
            asking_price=320000.0,
            reserve_minimum_price=300000.0,
            square_meters=180.0,
            status=PropertyStatus.AVAILABLE,
        ),
        PropertyListing(
            reference_code="SHOP-305",
            address="88 Main Market St",
            property_type=PropertyType.COMMERCIAL,
            listing_type=ListingType.FOR_RENT,
            asking_price=4000.0,
            reserve_minimum_price=3500.0,
            square_meters=90.0,
            status=PropertyStatus.AVAILABLE,
        ),
        PropertyListing(
            reference_code="LAND-409",
            address="North Valley Plot 7",
            property_type=PropertyType.LAND,
            listing_type=ListingType.FOR_SALE,
            asking_price=280000.0,
            reserve_minimum_price=250000.0,
            square_meters=500.0,
            status=PropertyStatus.AVAILABLE,
        ),
    ]

    yield listings

    # Teardown: reset transferred or reserved properties back to AVAILABLE
    for listing in listings:
        if listing.status in {
            PropertyStatus.SOLD,
            PropertyStatus.LEASED,
            PropertyStatus.UNDER_OFFER,
        }:
            listing.status = PropertyStatus.AVAILABLE