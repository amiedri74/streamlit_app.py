from __future__ import annotations

from abc import ABC, abstractmethod

from permit_monitor.models import Permit


class PermitScraper(ABC):
    name: str
    city: str

    @abstractmethod
    def search_by_license(self, license_number: str) -> list[Permit]:
        """Return permits associated with the supplied CSLB license number."""
