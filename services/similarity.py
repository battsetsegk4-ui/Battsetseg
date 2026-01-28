
from typing import Optional

from ..models import PropertyInput, Listing
from .utils import similarity_of_strings


def _numeric_similarity(subject_value: Optional[float], listing_value: Optional[float], max_rel_diff: float) -> float:
    """Numeric similarity: 1 - |a−b| / (|a|*max_rel_diff)."""
    if subject_value is None or listing_value is None:
        return 0.0
    if subject_value <= 0:
        return 0.0

    rel_diff = abs(subject_value - listing_value) / subject_value
    score = 1.0 - rel_diff / max_rel_diff
    return max(0.0, min(1.0, score))


def compute_similarity(subject: PropertyInput, listing: Listing) -> float:
    """Compute similarity score between subject and a listing (0..1)."""

    # Байршлын ижил төстэй байдал
    loc_subject = f"{subject.city} {subject.district} {subject.khoroo}"
    loc_listing = f"{listing.raw_location or ''} {listing.title}"
    location_score = similarity_of_strings(loc_subject, loc_listing)

    # Талбай
    area_score = _numeric_similarity(subject.area_m2, listing.area_m2, max_rel_diff=0.8)

    # Өрөөний тоо
    rooms_score = _numeric_similarity(
        float(subject.rooms) if subject.rooms is not None else None,
        float(listing.rooms) if listing.rooms is not None else None,
        max_rel_diff=2.0,
    )

    # Ашиглалт (барилгын он)
    year_score = _numeric_similarity(
        float(subject.year_built) if subject.year_built is not None else None,
        float(listing.year_built) if listing.year_built is not None else None,
        max_rel_diff=40.0,
    )

    # Давхар
    floor_score = _numeric_similarity(
        float(subject.floor) if subject.floor is not None else None,
        float(listing.floor) if listing.floor is not None else None,
        max_rel_diff=15.0,
    )

    # Жигнэлт
    weight_loc = 0.35
    weight_area = 0.25
    weight_rooms = 0.15
    weight_year = 0.10
    weight_floor = 0.15

    similarity = (
        location_score * weight_loc
        + area_score * weight_area
        + rooms_score * weight_rooms
        + year_score * weight_year
        + floor_score * weight_floor
    )

    return max(0.0, min(1.0, similarity))
