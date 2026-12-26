from typing import Dict, List, Set
from datetime import datetime, timedelta
from exceptions import (
    ValidationError, PropertyUnavailableError, OfferBelowReserveError,
    ViewingCollisionError, InvalidContractStateError
)
from models import (
    PropertyListing, ClientProfile, PropertyViewing, TransactionContract,
    PropertyStatus, ListingType, ContractStatus
)

class RealEstateCommissionCalculator:
    # Updated commission rates (residential sale: 3.0%, commercial rental: 1.5x)
    RESIDENTIAL_SALE_COMMISSION_RATE = 0.03        # 3.0%
    COMMERCIAL_SALE_COMMISSION_RATE = 0.04         # 4.0%
    RENTAL_COMMISSION_MONTHS_MULTIPLE = 1.0        # Equivalent to 1 month rent (residential)
    COMMERCIAL_RENTAL_COMMISSION_MULTIPLE = 1.5    # Equivalent to 1.5 months rent (commercial)

    @classmethod
    def calculate_commission(cls, listing: PropertyListing, final_price: float) -> float:
        if final_price <= 0:
            raise ValidationError("Final agreed price must be positive.")

        if listing.listing_type == ListingType.FOR_RENT:
            multiple = (
                cls.COMMERCIAL_RENTAL_COMMISSION_MULTIPLE
                if listing.property_type.value == "commercial"
                else cls.RENTAL_COMMISSION_MONTHS_MULTIPLE
            )
            return round(final_price * multiple, 2)

        rate = (
            cls.COMMERCIAL_SALE_COMMISSION_RATE
            if listing.property_type.value != "residential"
            else cls.RESIDENTIAL_SALE_COMMISSION_RATE
        )
        return round(final_price * rate, 2)

class PropertyTransactionManager:
    ALLOWED_CONTRACT_PROGRESSIONS: Dict[ContractStatus, Set[ContractStatus]] = {
        ContractStatus.DRAFT: {ContractStatus.EXECUTED, ContractStatus.TERMINATED},
        ContractStatus.EXECUTED: {ContractStatus.SETTLED, ContractStatus.TERMINATED},
        ContractStatus.SETTLED: set(),
        ContractStatus.TERMINATED: set()
    }

    def __init__(self):
        self.escrow_deposits: Dict[str, float] = {}
        self.listings: Dict[str, PropertyListing] = {}
        self.clients: Dict[str, ClientProfile] = {}
        self.viewings: List[PropertyViewing] = []
        self.contracts: List[TransactionContract] = []

    def register_listing(self, listing: PropertyListing) -> None:
        if listing.square_meters <= 0:
            raise ValidationError("Property square meters must be positive.")
        if listing.reserve_minimum_price <= 0 or listing.asking_price < listing.reserve_minimum_price:
            raise ValidationError("Invalid reserve minimum price or asking price.")
        self.listings[listing.id] = listing




    def register_client(self, client: ClientProfile) -> None:
        self.clients[client.id] = client

    def schedule_viewing(self, property_id: str, client_id: str, start_time: datetime, duration_minutes: int = 45) -> PropertyViewing:
        listing = self.listings.get(property_id)
        client = self.clients.get(client_id)
        if not listing or not client:
            raise ValidationError("Property listing or client does not exist.")

        if listing.status not in {PropertyStatus.AVAILABLE, PropertyStatus.UNDER_OFFER}:
            raise PropertyUnavailableError("Cannot schedule viewings for an unlisted or finalized property.")

        new_end_time = start_time + timedelta(minutes=duration_minutes)

        # Overlapping interval: start1 < end2 and start2 < end1
        for v in self.viewings:
            if v.property_id == property_id:
                if (start_time < v.end_time) and (v.scheduled_time < new_end_time):
                    raise ViewingCollisionError("Property already has a scheduled viewing in this timeslot.")

        viewing = PropertyViewing(
            property_id=listing.id,
            client_id=client.id,
            scheduled_time=start_time,
            duration_minutes=duration_minutes
        )
        self.viewings.append(viewing)
        return viewing

    def submit_contract_offer(self, property_id: str, client_id: str, offered_price: float) -> TransactionContract:
        listing = self.listings.get(property_id)
        client = self.clients.get(client_id)
        if not listing or not client:
            raise ValidationError("Invalid listing or client reference.")

        if listing.status != PropertyStatus.AVAILABLE:
            raise PropertyUnavailableError("Property is not available for new purchase offers.")

        if offered_price < listing.reserve_minimum_price:
            raise OfferBelowReserveError(
                f"Offer of {offered_price} is strictly below reserve minimum price of {listing.reserve_minimum_price}."
            )

        if not client.is_financially_preapproved and offered_price > client.max_budget:
            raise ValidationError("Client budget and financing pre-approval check failed.")

        commission = RealEstateCommissionCalculator.calculate_commission(listing, offered_price)
        contract = TransactionContract(
            property_id=listing.id,
            client_id=client.id,
            agreed_price=offered_price,
            commission_amount=commission,
            status=ContractStatus.DRAFT
        )

        listing.status = PropertyStatus.UNDER_OFFER
        self.contracts.append(contract)
        return contract

    def advance_contract_state(self, contract_id: str, next_status: ContractStatus) -> None:
        contract = next((c for c in self.contracts if c.id == contract_id), None)
        if not contract:
            raise ValidationError("Contract not found.")

        allowed = self.ALLOWED_CONTRACT_PROGRESSIONS.get(contract.status, set())
        if next_status not in allowed:
            raise InvalidContractStateError(
                f"Cannot advance contract from {contract.status.value} to {next_status.value}."
            )

        contract.status = next_status
        listing = self.listings[contract.property_id]

        if next_status == ContractStatus.SETTLED:
            listing.status = PropertyStatus.SOLD if listing.listing_type == ListingType.FOR_SALE else PropertyStatus.LEASED
        elif next_status == ContractStatus.TERMINATED:
            listing.status = PropertyStatus.AVAILABLE

    def deposit_escrow(self, contract_id: str, amount: float) -> float:
        contract = next((c for c in self.contracts if c.id == contract_id), None)
        if not contract:
            raise ValidationError("Contract not found for escrow deposit.")
        if contract.status not in {ContractStatus.DRAFT, ContractStatus.EXECUTED}:
            raise InvalidContractStateError("Escrow deposits are only allowed for active contracts.")
        if amount <= 0:
            raise ValidationError("Escrow deposit amount must be positive.")
        self.escrow_deposits[contract_id] = self.escrow_deposits.get(contract_id, 0.0) + amount
        return self.escrow_deposits[contract_id]

    def get_contract_by_id(self, contract_id: str) -> TransactionContract:
        contract = next((c for c in self.contracts if c.id == contract_id), None)
        if not contract:
            raise ValidationError("Contract not found.")
        return contract

    def get_contract_summary(self, contract_id: str) -> Dict[str, object]:
        contract = self.get_contract_by_id(contract_id)
        return {
            "contract_id": contract.id,
            "property_id": contract.property_id,
            "client_id": contract.client_id,
            "agreed_price": contract.agreed_price,
            "commission_amount": contract.commission_amount,
            "status": contract.status.value,
            "escrow_deposited": self.escrow_deposits.get(contract.id, 0.0),
        }
