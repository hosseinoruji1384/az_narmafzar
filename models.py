from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
from typing import List, Optional
import uuid

class PropertyType(Enum):
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"
    LAND = "land"

class ListingType(Enum):
    FOR_SALE = "for_sale"
    FOR_RENT = "for_rent"

class PropertyStatus(Enum):
    AVAILABLE = "available"
    UNDER_OFFER = "under_offer"
    SOLD = "sold"
    LEASED = "leased"
    DELISTED = "delisted"

class ContractStatus(Enum):
    DRAFT = "draft"
    EXECUTED = "executed"
    SETTLED = "settled"
    TERMINATED = "terminated"

@dataclass
class PropertyListing:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    reference_code: str = "PROP-101"
    address: str = ""
    property_type: PropertyType = PropertyType.RESIDENTIAL
    listing_type: ListingType = ListingType.FOR_SALE
    asking_price: float = 250000.0
    reserve_minimum_price: float = 230000.0
    square_meters: float = 120.0
    status: PropertyStatus = PropertyStatus.AVAILABLE
    owner_id: str = ""

@dataclass
class ClientProfile:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    full_name: str = ""
    phone_number: str = ""
    max_budget: float = 300000.0
    is_financially_preapproved: bool = True

@dataclass
class PropertyViewing:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    property_id: str = ""
    client_id: str = ""
    scheduled_time: datetime = field(default_factory=datetime.utcnow)
    duration_minutes: int = 45

    @property
    def end_time(self) -> datetime:
        return self.scheduled_time + timedelta(minutes=self.duration_minutes)

@dataclass
class TransactionContract:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    property_id: str = ""
    client_id: str = ""
    agreed_price: float = 0.0
    commission_amount: float = 0.0
    status: ContractStatus = ContractStatus.DRAFT
