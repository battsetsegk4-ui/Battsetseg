from dataclasses import dataclass
from typing import Optional, List


@dataclass
class PropertyInput:
    """Subject property input from the analyst."""
    property_type: str
    city: str
    district: str
    khoroo: str
    address_extra: str
    area_m2: float
    year_built: Optional[int]
    building_floors: Optional[int]
    floor: Optional[int]
    rooms: Optional[int]


@dataclass
class Listing:
    """Raw listing scraped from a public website."""
    source: str              # e.g. "unegui", "remax", "osmo"
    title: str
    url: str
    image_url: Optional[str]
    date: Optional[str]
    area_m2: Optional[float]
    price_mnt: Optional[float]
    rooms: Optional[int]
    floor: Optional[int]
    year_built: Optional[int]
    raw_location: Optional[str]
    similarity: float = 0.0


@dataclass
class Adjustment:
    """Adjustments applied to a comparable listing (percentages)."""
    deal_adj_pct: float
    location_adj_pct: float
    other_adj_pct: float
    total_adj_pct: float


@dataclass
class ValuatedListing:
    """Listing after adjustments and weighting."""
    listing: Listing
    adjustment: Adjustment
    price_per_m2: float
    adjusted_price_per_m2: float
    weight_pct: float
    weighted_price_per_m2: float


@dataclass
class ValuationResult:
    """Final valuation output for the subject property."""
    subject: PropertyInput
    comps: List[ValuatedListing]
    weighted_avg_price_per_m2: float
    total_value_mnt: float
