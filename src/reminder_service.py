"""Nonprofit deadline decisions and their Infrai delivery setup."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
from typing import Any

from infrai import Infrai


@dataclass(frozen=True)
class Deadline:
    donor_receipts_due: date
    volunteer_orientation: date
    campaign_report_due: date


@dataclass(frozen=True)
class Reminder:
    kind: str
    due: date
    message: str


def due_reminders(deadlines: Deadline, today: date) -> list[Reminder]:
    """Return reminders due today, preserving the nonprofit's reporting order."""
    candidates = [
        Reminder("donor_receipt", deadlines.donor_receipts_due, "Send donor receipts."),
        Reminder("volunteer_orientation", deadlines.volunteer_orientation, "Remind volunteers about orientation."),
        Reminder("campaign_report", deadlines.campaign_report_due, "Prepare the campaign report."),
    ]
    return [item for item in candidates if item.due == today]


def provision_and_schedule(client: Infrai, webhook: str, cron_expr: str) -> dict[str, Any]:
    """Create the DLQ, source queue, and daily delivery schedule."""
    client.create_queue("nonprofit-reminders-dlq")
    queue = client.create_queue("nonprofit-reminders", "nonprofit-reminders-dlq", 3)
    cron = client.create_cron(cron_expr, webhook)
    return {"queue": queue, "cron": cron}


def publish_due(client: Infrai, queue: str, deadlines: Deadline, today: date) -> list[dict[str, Any]]:
    results = []
    for reminder in due_reminders(deadlines, today):
        payload = asdict(reminder)
        payload["due"] = reminder.due.isoformat()
        results.append(client.publish(queue, payload))
    return results
