from __future__ import annotations

import logging

from .base import PermitScraper
from permit_monitor.models import Permit

LOGGER = logging.getLogger(__name__)


class PlaceholderScraper(PermitScraper):
    """Safe default for portals that need site-specific implementation.

    Many municipal permit sites block automated use, require CAPTCHA, or do not
    expose contractor-license search. This placeholder keeps the monitor running
    while making the missing integration explicit in logs.
    """

    def __init__(self, name: str, city: str, portal_url: str) -> None:
        self.name = name
        self.city = city
        self.portal_url = portal_url

    def search_by_license(self, license_number: str) -> list[Permit]:
        LOGGER.warning(
            "%s scraper is not configured for automated searches; check %s manually for CSLB %s",
            self.name,
            self.portal_url,
            license_number,
        )
        return []


SCRAPER_REGISTRY = {
    "ladbs": PlaceholderScraper("ladbs", "Los Angeles", "https://www.ladbsservices2.lacity.org/OnlineServices/"),
    "la_county": PlaceholderScraper("la_county", "Los Angeles County", "https://epicla.lacounty.gov/"),
    "glendale": PlaceholderScraper("glendale", "Glendale", "https://www.glendaleca.gov/"),
    "pasadena": PlaceholderScraper("pasadena", "Pasadena", "https://www.cityofpasadena.net/planning/"),
    "burbank": PlaceholderScraper("burbank", "Burbank", "https://www.burbankca.gov/"),
}
