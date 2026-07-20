from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Permit:
    permit_number: str
    city: str
    address: str = ""
    issue_date: str = ""
    license_number: str = ""
    contractor_name: str = ""
    permit_type: str = ""
    status: str = ""
    source_url: str = ""
