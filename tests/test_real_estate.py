import pytest
from datetime import datetime, timedelta
from exceptions import (
    OfferBelowReserveError, ViewingCollisionError,
    PropertyUnavailableError, InvalidContractStateError
)
from models import (
    PropertyListing, ClientProfile, PropertyType,
    PropertyStatus, ContractStatus, ListingType
)
from services import RealEstateCommissionCalculator, PropertyTransactionManager

@pytest.mark.parametrize("property_type, listing_type, price, expected_commission", [
    (PropertyType.RESIDENTIAL, ListingType.FOR_SALE, 200000.0, 6000.0),    # Residential sale: 3% of 200,000
    (PropertyType.COMMERCIAL, ListingType.FOR_SALE, 1000000.0, 40000.0),   # Office/commercial sale: 4% of 1,000,000
    (PropertyType.RESIDENTIAL, ListingType.FOR_RENT, 2500.0, 2500.0),      # Residential rental: 1 month of rent
    (PropertyType.COMMERCIAL, ListingType.FOR_RENT, 2500.0, 3750.0),       # Office/commercial rental: 1.5 months of rent
])
def test_commission_calculation_matrix(property_type, listing_type, price, expected_commission):
    listing = PropertyListing(property_type=property_type, listing_type=listing_type)

    commission = RealEstateCommissionCalculator.calculate_commission(listing, price)

    assert commission == expected_commission

def test_prevent_viewing_timeslot_collision(residential_condo, verified_buyer):
    second_client = ClientProfile(full_name="Someone")

    manager = PropertyTransactionManager()
    manager.register_listing(residential_condo)
    manager.register_client(verified_buyer)
    manager.register_client(second_client)

    base_time = datetime(2025, 7, 1, 14, 0, 0)
    manager.schedule_viewing(residential_condo.id, verified_buyer.id, base_time, duration_minutes=45)

    overlapping_time = datetime(2025, 7, 1, 14, 30, 0)
    with pytest.raises(ViewingCollisionError):
        manager.schedule_viewing(residential_condo.id, second_client.id, overlapping_time, duration_minutes=45)

    assert len(manager.viewings) == 1

def test_offer_below_reserve_price_rejected(residential_condo, verified_buyer):
    manager = PropertyTransactionManager()
    manager.register_listing(residential_condo)
    manager.register_client(verified_buyer)

    # Reserve minimum is 280,000
    with pytest.raises(OfferBelowReserveError) as exc:
        manager.submit_contract_offer(residential_condo.id, verified_buyer.id, offered_price=275000.0)
    assert exc.type is OfferBelowReserveError
    assert "below reserve minimum" in str(exc.value)

def test_contract_execution_and_settlement_lifecycle(residential_condo, verified_buyer):
    manager = PropertyTransactionManager()
    manager.register_listing(residential_condo)
    manager.register_client(verified_buyer)

    contract = manager.submit_contract_offer(residential_condo.id, verified_buyer.id, offered_price=290000.0)
    assert residential_condo.status == PropertyStatus.UNDER_OFFER
    assert contract.status == ContractStatus.DRAFT

    manager.advance_contract_state(contract.id, ContractStatus.EXECUTED)
    manager.advance_contract_state(contract.id, ContractStatus.SETTLED)

    assert contract.status == ContractStatus.SETTLED
    assert residential_condo.status == PropertyStatus.SOLD
