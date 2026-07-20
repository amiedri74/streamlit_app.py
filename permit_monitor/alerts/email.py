from __future__ import annotations

import smtplib
from email.message import EmailMessage
from typing import Any

from permit_monitor.models import Permit


def format_permit_alert(permit: Permit) -> str:
    return (
        f"City: {permit.city}\n\n"
        f"Permit:\n{permit.permit_number}\n\n"
        f"Address:\n{permit.address or 'Unknown'}\n\n"
        f"Issue Date:\n{permit.issue_date or 'Unknown'}\n\n"
        f"Permit Type:\n{permit.permit_type or 'Unknown'}\n\n"
        f"Status:\n{permit.status or 'Unknown'}\n\n"
        f"Source:\n{permit.source_url or 'Unavailable'}\n\n"
        "Please verify this project."
    )


def send_email_alert(config: dict[str, Any], permits: list[Permit]) -> None:
    if not permits or not config.get("enabled"):
        return

    message = EmailMessage()
    message["Subject"] = f"New permit found for CSLB #{permits[0].license_number}"
    message["From"] = config["from_addr"]
    message["To"] = ", ".join(config["to_addrs"])
    message.set_content("\n\n---\n\n".join(format_permit_alert(permit) for permit in permits))

    with smtplib.SMTP(config["smtp_host"], int(config.get("smtp_port", 587))) as smtp:
        smtp.starttls()
        if config.get("username"):
            smtp.login(config["username"], config.get("password", ""))
        smtp.send_message(message)
