
from abc import ABC, abstractmethod
from typing import List

import requests
from bs4 import BeautifulSoup

from ..models import Listing
from .. import config


class BaseScraper(ABC):
    """Бүх зарын scraper-уудын abstract суурь класс."""

    source_name: str

    def _get(self, url: str) -> BeautifulSoup:
        """HTTP GET хийж BeautifulSoup объект буцаана."""
        headers = {"User-Agent": config.USER_AGENT}
        resp = requests.get(url, headers=headers, timeout=config.REQUEST_TIMEOUT)
        resp.raise_for_status()
        return BeautifulSoup(resp.text, "lxml")

    @abstractmethod
    def search(self, query: str, max_results: int) -> List[Listing]:
        """Өгөгдсөн хайлтын үгээр зар хайж, Listing жагсаалт буцаана."""
        raise NotImplementedError
