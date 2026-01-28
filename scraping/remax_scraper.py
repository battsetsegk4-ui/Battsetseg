from typing import List

from bs4 import BeautifulSoup

from .base import BaseScraper
from ..models import Listing
from ..services.utils import parse_price_to_mnt, parse_area_m2, parse_rooms, parse_floor, parse_year


class RemaxScraper(BaseScraper):
    source_name = "remax.mn"

    BASE_SEARCH_URL = "https://www.remax.mn/PublicListingList.aspx"

    def search(self, query: str, max_results: int) -> List[Listing]:
        # RE/MAX Mongolia supports text search via ?q= for public listing page in many deployments.
        # If this fails, the HTML structure / query parameters may need adjustment.
        url = f"{self.BASE_SEARCH_URL}?q={query}"
        soup = self._get(url)

        listings: List[Listing] = []

        # Listing cards: best-effort selectors.
        cards = soup.select(".listing") or soup.select(".property-item") or soup.select(".property")
        for card in cards:
            if len(listings) >= max_results:
                break

            a_tag = card.select_one("a[href]")
            if not a_tag:
                continue
            href = a_tag.get("href")
            if href.startswith("/"):
                url_full = "https://www.remax.mn" + href
            else:
                url_full = href

            title = (card.select_one(".property-title") or a_tag).get_text(strip=True)
            price_text = (card.select_one(".property-price") or card).get_text(" ", strip=True)
            area_text = (card.select_one(".property-area") or card).get_text(" ", strip=True)
            meta_text = card.get_text(" ", strip=True)

            price = parse_price_to_mnt(price_text)
            area = parse_area_m2(area_text)
            rooms = parse_rooms(meta_text)
            floor, total_floors = parse_floor(meta_text)
            year_built = parse_year(meta_text)

            img_tag = card.select_one("img")
            image_url = img_tag.get("data-src") if img_tag and img_tag.get("data-src") else (img_tag.get("src") if img_tag else None)

            location_el = card.select_one(".property-location") or card.select_one(".location")
            raw_location = location_el.get_text(strip=True) if location_el else None

            date_el = card.select_one(".property-date") or card.select_one(".date")
            date_str = date_el.get_text(strip=True) if date_el else None

            listings.append(
                Listing(
                    source=self.source_name,
                    title=title,
                    url=url_full,
                    image_url=image_url,
                    date=date_str,
                    area_m2=area,
                    price_mnt=price,
                    rooms=rooms,
                    floor=floor,
                    year_built=year_built,
                    raw_location=raw_location,
                )
            )

        return listings
