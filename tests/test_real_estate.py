import pytest
from datetime import datetime, timedelta
from exceptions import (
    OfferBelowReserveError, ViewingCollisionError,
    PropertyUnavailableError, InvalidContractStateError
)
from models import PropertyStatus, ContractStatus, ListingType
from services import RealEstateCommissionCalculator, PropertyTransactionManager

@pytest.mark.parametrize("price,is_commercial,is_rental,expected_commission", [
    (200000.0, False, False, 5000.0),    # Residential sale: 2.5% of 200,000 = 5,000
    (1000000.0, True, False, 40000.0),   # Commercial sale: 4.0% of 1,000,000 = 40,000
    (2500.0, False, True, 2500.0),       # Rental lease: 1.0x monthly rent = 2,500
])
def test_commission_calculation_matrix(price, is_commercial, is_rental, expected_commission, residential_condo, commercial_office):
    if is_rental:
        residential_condo.listing_type = ListingType.FOR_RENT
        comm = RealEstateCommissionCalculator.calculate_commission(residential_condo, price)
    elif is_commercial:
        comm = RealEstateCommissionCalculator.calculate_commission(commercial_office, price)
    else:
        comm = RealEstateCommissionCalculator.calculate_commission(residential_condo, price)
    assert comm == expected_commission

def test_prevent_viewing_timeslot_collision(residential_condo, verified_buyer):
    manager = PropertyTransactionManager()
    manager.register_listing(residential_condo)
    manager.register_client(verified_buyer)

    base_time = datetime(2025, 7, 1, 14, 0, 0)
    manager.schedule_viewing(residential_condo.id, verified_buyer.id, base_time, duration_minutes=45)

    # Collision slot: starts at 14:30 (overlaps with 14:00 - 14:45)
    overlapping_time = datetime(2025, 7, 1, 14, 30, 0)
    with pytest.raises(ViewingCollisionError):
        manager.schedule_viewing(residential_condo.id, verified_buyer.id, overlapping_time, duration_minutes=45)

def test_offer_below_reserve_price_rejected(residential_condo, verified_buyer):
    manager = PropertyTransactionManager()
    manager.register_listing(residential_condo)
    manager.register_client(verified_buyer)

    # Reserve minimum is 280,000
    with pytest.raises(OfferBelowReserveError) as exc:
        manager.submit_contract_offer(residential_condo.id, verified_buyer.id, offered_price=275000.0)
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
