from __future__ import annotations

import logging
from pathlib import Path
from .alerts.email import send_email_alert
from .config import load_config
from .db import connect, list_pending_alert_permits, mark_alerts_sent, upsert_permits
from .models import Permit
from .scrapers.static_sources import SCRAPER_REGISTRY

LOGGER = logging.getLogger(__name__)


def run_once(config_path: str | Path = "config.yaml") -> list[Permit]:
    config = load_config(config_path)
    license_number = str(config.get("license_number", "981578"))
    all_permits: list[Permit] = []

    for source in config.get("sources", []):
        if not source.get("enabled", True):
            continue
        scraper = SCRAPER_REGISTRY.get(source["name"])
        if scraper is None:
            LOGGER.warning("Unknown scraper configured: %s", source["name"])
            continue
        all_permits.extend(scraper.search_by_license(license_number))

    alert_config = config.get("alert_email", {})
    with connect(config.get("database_path", "database.db")) as conn:
        new_permits = upsert_permits(conn, all_permits)
        if alert_config.get("enabled"):
            pending_alerts = list_pending_alert_permits(conn)
            send_email_alert(alert_config, pending_alerts)
            mark_alerts_sent(conn, pending_alerts)

    return new_permits
