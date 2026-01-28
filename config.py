"""Configuration and constants for the collateral valuation system."""

# --- Scraping configuration ---
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0 Safari/537.36"
)

REQUEST_TIMEOUT = 15

# How many raw listings to fetch from each source before similarity filtering
LISTINGS_PER_SOURCE = 30

# --- Valuation parameters ---

# Deal adjustment (Хэлцлийн тохируулга) – always -5%
DEAL_ADJUSTMENT_PCT = -5.0

# Location adjustment boundaries
LOCATION_ADJ_MIN_PCT = -7.0
LOCATION_ADJ_MAX_PCT = 7.0

# Other adjustment boundaries (year, construction, floor, rooms)
OTHER_ADJ_MIN_PCT = -7.0
OTHER_ADJ_MAX_PCT = 8.0

# Maximum allowed sum of absolute adjustments for each comparable (% points)
TOTAL_ABS_ADJ_MAX_PCT = 20.0

# Minimum similarity score to consider a listing as comparable
MIN_SIMILARITY_SCORE = 0.35

# Default weights if three listings have very close similarity
DEFAULT_WEIGHTS = [0.4, 0.35, 0.25]
