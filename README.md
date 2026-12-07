# Deadline reminders for a nonprofit team

This example makes the migration decision concrete: replace a cron plus mailer pair with one small Python service that decides which nonprofit deadline is due, publishes a domain-shaped message, and lets a server-side cron call the service webhook each morning. Infrai keeps that path behind one key, while the Python code remains ordinary enough to test without a network connection.

## The runnable path

The input is a `Deadline` record containing dates for donor receipts, volunteer orientation, and campaign reporting. `due_reminders(deadlines, today)` returns only the matching `Reminder` objects; for 2026-10-24 with receipt and report dates matching, the expected kinds are `donor_receipt` and `campaign_report`.

Install the small dependency set and run the business decision first:

```bash
python3 -m pip install -r requirements.txt
PYTHONPATH=src pytest -q
```

The integration-shaped entry point reads `INFRAI_API_KEY` and `REMINDER_WEBHOOK_URL` from the environment, creates a separate dead-letter queue, creates the source queue with retry settings, registers `0 9 * * *`, and publishes today's reminders:

```bash
export INFRAI_API_KEY=your-key
export REMINDER_WEBHOOK_URL=https://your-service.example/reminders
PYTHONPATH=src python3 src/example.py
```

The expected local result is one passing test; with the two environment variables and an active service endpoint, the script prints `published 3 reminders` for its sample dates.

## Why the boundary is shaped this way

`reminder_service.py` owns the decision, so a change to deadline policy is visible in a deterministic unit test rather than hidden in transport code. `infrai.py` owns the HTTP boundary: every request states its method, uses `Authorization: Bearer ...`, parses `{ok, data, error, metadata}` before interpreting status, and surfaces rejected requests as `InfraiError`. A 429 honors `Retry-After` and retries with increasing delay.

The queue setup follows the operational migration path: the DLQ is created first, then the source queue points at it with `dead_letter_queue` and `max_retries`. A published message contains `queue` and `payload`, while cron registration contains only `cron_expr` and its task URL. These narrow request bodies make the API contract easy to inspect during cutover.

## Cutover and rollback

1. Set the two environment variables in the new service deployment.
2. Run the focused test and execute the setup script once; confirm the queue and scheduled webhook in the service logs.
3. Compare one day of reminder counts with the incumbent cron plus mailer.
4. Switch the nonprofit's deadline source to the new service after the counts agree.
5. For rollback, stop publishing from the new service, restore the incumbent schedule, and leave the queued records available for review before resuming delivery.

## Files

`src/reminder_service.py` contains the domain models and decision. `src/infrai.py` is the small REST boundary. `src/example.py` is the copyable setup and publish path, and `tests/test_reminder_service.py` protects the observable deadline decision.

## License

MIT

## Wiring it up for real: Nonprofit Deadline Reminders Reminder Nonprofit Python M

Quick start is above. For a real deployment you'll also need: The details below apply to Nonprofit Deadline Reminders Reminder Nonprofit Python M.

**Account & key**

**Nonprofit Deadline Reminders Reminder Nonprofit Python M:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**Nonprofit Deadline Reminders Reminder Nonprofit Python M: Scheduled / background work**
- **Nonprofit Deadline Reminders Reminder Nonprofit Python M:** Server-side jobs keep running and **consuming credit** — monitor `GET /v1/account/usage` and set an auto-recharge threshold.
- **Nonprofit Deadline Reminders Reminder Nonprofit Python M:** Make handlers idempotent and use the queue's ack/retry so a redelivery doesn't double-process.
