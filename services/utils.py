import re
from typing import Optional
from dateutil import parser as date_parser


PRICE_RE = re.compile(r"([0-9][0-9\s,]*)")
AREA_RE = re.compile(r"([0-9]+(?:\.[0-9]+)?)\s*(?:м2|m2|m²|м.кв|мкв)", re.IGNORECASE)
ROOM_RE = re.compile(r"(\d+)\s*-?\s*өрөө")
FLOOR_RE = re.compile(r"(\d+)/(\d+)")
YEAR_RE = re.compile(r"(20[0-4]\d|19[5-9]\d)")  # simple 1950-2049


def parse_price_to_mnt(text: str) -> Optional[float]:
    """Best-effort parsing of price in MNT from Mongolian text."""
    if not text:
        return None
    m = PRICE_RE.search(text.replace(' ', ' '))
    if not m:
        return None
    raw = m.group(1).replace(' ', '').replace(',', '')
    try:
        value = float(raw)
    except ValueError:
        return None

    # Heuristic: if the number is relatively small (< 10 million), assume it's in millions
    if value < 10_000_000:
        # Many Mongolian sites show prices as e.g. "280 сая" or "280 сая ₮" but we lose the word "сая".
        # In that case we expect 3-digit numbers and multiply by 1e6.
        if 100 <= value <= 999:
            value *= 1_000_000
    return value


def parse_area_m2(text: str) -> Optional[float]:
    if not text:
        return None
    m = AREA_RE.search(text.replace(' ', ' '))
    if not m:
        return None
    try:
        return float(m.group(1))
    except ValueError:
        return None


def parse_rooms(text: str) -> Optional[int]:
    if not text:
        return None
    m = ROOM_RE.search(text)
    if m:
        try:
            return int(m.group(1))
        except ValueError:
            return None
    # fallback: sometimes just "3 өрөө" -> extract leading integer
    m = re.search(r"^(\d+)", text.strip())
    if m:
        try:
            return int(m.group(1))
        except ValueError:
            return None
    return None


def parse_floor(text: str):
    """Return (floor, total_floors) if found."""
    if not text:
        return None, None
    m = FLOOR_RE.search(text)
    if not m:
        return None, None
    try:
        return int(m.group(1)), int(m.group(2))
    except ValueError:
        return None, None


def parse_year(text: str) -> Optional[int]:
    if not text:
        return None
    m = YEAR_RE.search(text)
    if not m:
        return None
    try:
        return int(m.group(1))
    except ValueError:
        return None


def safe_parse_date(text: str) -> Optional[str]:
    """Return ISO date string if possible, else original text."""
    if not text:
        return None
    try:
        dt = date_parser.parse(text, dayfirst=True, fuzzy=True)
        return dt.date().isoformat()
    except Exception:
        return text.strip() or None


def normalized_str(s: Optional[str]) -> str:
    return (s or '').strip().lower()


def similarity_of_strings(a: str, b: str) -> float:
    """Very simple token-based similarity between two Mongolian strings (0..1)."""
    a = normalized_str(a)
    b = normalized_str(b)
    if not a or not b:
        return 0.0
    tokens_a = set(re.split(r"\s+", a))
    tokens_b = set(re.split(r"\s+", b))
    if not tokens_a or not tokens_b:
        return 0.0
    common = tokens_a & tokens_b
    return len(common) / max(len(tokens_a), len(tokens_b))


def clamp(value: float, min_value: float, max_value: float) -> float:
    return max(min_value, min(max_value, value))
