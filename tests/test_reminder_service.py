from datetime import date

from reminder_service import Deadline, due_reminders


def test_only_deadlines_due_today_are_selected():
    today = date(2026, 10, 24)
    deadlines = Deadline(today, date(2026, 10, 25), today)

    selected = due_reminders(deadlines, today)

    assert [item.kind for item in selected] == ["donor_receipt", "campaign_report"]
    assert [item.message for item in selected] == ["Send donor receipts.", "Prepare the campaign report."]
