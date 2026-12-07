"""Runnable setup and one deadline evaluation for the reminder service."""
from datetime import date
import os

from infrai import Infrai
from reminder_service import Deadline, provision_and_schedule, publish_due


def main() -> None:
    client = Infrai()
    provision_and_schedule(client, os.environ["REMINDER_WEBHOOK_URL"], "0 9 * * *")
    deadlines = Deadline(date.today(), date.today(), date.today())
    published = publish_due(client, "nonprofit-reminders", deadlines, date.today())
    print(f"published {len(published)} reminders")


if __name__ == "__main__":
    main()
