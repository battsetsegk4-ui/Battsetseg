from typing import List

from ..models import PropertyInput, Listing, Adjustment, ValuatedListing, ValuationResult
from .utils import clamp
from . import similarity as sim_mod
from .. import config


def _compute_location_adjustment(subject: PropertyInput, listing: Listing) -> float:
    """Heuristic location adjustment within [-7, 7] percent.

    Rule of thumb:
    - Same district -> 0%
    - Different district but within same city -> -3%
    - Different city -> -5%
    (Analyst can later override if necessary.)
    """
    subj_dist = (subject.district or '').strip().lower()
    list_loc = (listing.raw_location or listing.title or '').strip().lower()

    if subj_dist and subj_dist in list_loc:
        base = 0.0
    else:
        # assume slightly inferior comparables if location text does not match
        base = -3.0
        subj_city = (subject.city or '').strip().lower()
        if subj_city and subj_city not in list_loc:
            base = -5.0

    return clamp(base, config.LOCATION_ADJ_MIN_PCT, config.LOCATION_ADJ_MAX_PCT)


def _compute_other_adjustment(subject: PropertyInput, listing: Listing) -> float:
    """Heuristic adjustment for year, structure, floor, rooms within [-7, 8] percent."""
    adj = 0.0

    # Year built: newer is better
    if subject.year_built and listing.year_built:
        year_diff = listing.year_built - subject.year_built
        # 10 years difference -> about 3 percentage points
        adj += -0.3 * year_diff

    # Floor: mid floors usually more attractive than very low/high
    if subject.floor and listing.floor:
        floor_diff = listing.floor - subject.floor
        adj += -0.4 * floor_diff

    # Rooms: more rooms with same area is usually better layout
    if subject.rooms and listing.rooms:
        rooms_diff = listing.rooms - subject.rooms
        adj += -0.8 * rooms_diff

    # Clamp to configured boundaries
    return clamp(adj, config.OTHER_ADJ_MIN_PCT, config.OTHER_ADJ_MAX_PCT)


def _enforce_total_adjustment_limit(deal_adj: float, loc_adj: float, other_adj: float) -> Adjustment:
    """Scale location+other adjustments if total absolute exceeds configured max."""
    total_abs = abs(deal_adj) + abs(loc_adj) + abs(other_adj)
    if total_abs <= config.TOTAL_ABS_ADJ_MAX_PCT:
        total_pct = deal_adj + loc_adj + other_adj
        return Adjustment(deal_adj, loc_adj, other_adj, total_pct)

    # Scale location + other while keeping deal adjustment fixed (policy-driven)
    remaining = max(config.TOTAL_ABS_ADJ_MAX_PCT - abs(deal_adj), 0.0)
    dynamic_sum = abs(loc_adj) + abs(other_adj) or 1.0
    scale = remaining / dynamic_sum
    loc_adj_scaled = loc_adj * scale
    other_adj_scaled = other_adj * scale
    total_pct = deal_adj + loc_adj_scaled + other_adj_scaled
    return Adjustment(deal_adj, loc_adj_scaled, other_adj_scaled, total_pct)


def valuate_listings(subject: PropertyInput, listings: List[Listing]) -> ValuationResult:
    """End-to-end valuation for a subject property using raw listings."""
    # 1) Compute similarity for all listings
    for lst in listings:
        lst.similarity = sim_mod.compute_similarity(subject, lst)

    # 2) Filter by minimum similarity and sort
    comparable = [l for l in listings if l.similarity >= config.MIN_SIMILARITY_SCORE and l.price_mnt and l.area_m2]
    comparable.sort(key=lambda x: x.similarity, reverse=True)

    top3 = comparable[:3]
    if not top3:
        raise ValueError("Тохирох харьцуулалтын зар олдсонгүй. Оруулсан мэдээллээ шалгана уу.")

    # 3) Base indicators + adjustments
    valuated: List[ValuatedListing] = []
    for lst in top3:
        price_per_m2 = lst.price_mnt / lst.area_m2
        deal_adj = config.DEAL_ADJUSTMENT_PCT
        loc_adj = _compute_location_adjustment(subject, lst)
        other_adj = _compute_other_adjustment(subject, lst)
        adj_obj = _enforce_total_adjustment_limit(deal_adj, loc_adj, other_adj)

        adjusted_price_per_m2 = price_per_m2 * (1.0 + adj_obj.total_adj_pct / 100.0)

        # weights assigned later
        valuated.append(
            ValuatedListing(
                listing=lst,
                adjustment=adj_obj,
                price_per_m2=price_per_m2,
                adjusted_price_per_m2=adjusted_price_per_m2,
                weight_pct=0.0,
                weighted_price_per_m2=0.0,
            )
        )

    # 4) Assign weights based on relative similarity
    sims = [v.listing.similarity for v in valuated]
    sim_sum = sum(sims) or 1.0
    normalized = [s / sim_sum for s in sims]

    # If similarities are almost equal, use predefined weights
    if max(normalized) - min(normalized) < 0.05 and len(valuated) == 3:
        base_weights = config.DEFAULT_WEIGHTS
    else:
        base_weights = normalized

    # Convert to percentage weights that sum to 100
    total_weight = sum(base_weights) or 1.0
    pct_weights = [w / total_weight * 100.0 for w in base_weights]

    for v, w_pct in zip(valuated, pct_weights):
        v.weight_pct = w_pct
        v.weighted_price_per_m2 = v.adjusted_price_per_m2 * (w_pct / 100.0)

    # 5) Weighted average and total value
    weighted_avg = sum(v.weighted_price_per_m2 for v in valuated)
    total_value = weighted_avg * subject.area_m2

    return ValuationResult(
        subject=subject,
        comps=valuated,
        weighted_avg_price_per_m2=weighted_avg,
        total_value_mnt=total_value,
    )
