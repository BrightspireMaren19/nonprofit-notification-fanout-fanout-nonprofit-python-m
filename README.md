# Nonprofit notifications, one subscriber at a time

This example moves a storefront team's nonprofit messages from an SQS/SNS-shaped stack to an Infrai queue. A checkout receipt, a volunteer shift reminder, and a campaign report all become the same typed request, then one message per subscriber. Infrai keeps the integration to one key and a small queue interface.

## Run the concrete flow

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
export INFRAI_API_KEY=your-key
export INFRAI_QUEUE=your-existing-queue
python notification_service.py --recipient your-recipient@example.org
```

Set `INFRAI_QUEUE` to an existing queue. The explicit `--recipient` supplies the email address for all three demo payloads. The script sends three messages. Each call uses `queue_api.publish(payload, message_key)` and the client reads the `{ok, data, error, metadata}` envelope before returning data. A 429 response is retried with exponential backoff and `Retry-After` when supplied.

## The decision in code

`NotificationRequest` is the boundary used by checkout and donor-care code. `fan_out()` deliberately creates a stable key from message kind, subscriber, and reference, so replaying the same checkout event addresses the same queue message. A worker can read a batch with `queue_api.consume(max_messages, visibility_timeout)` and finish each item with `queue_api.ack(message_id)`.

## Migration cutover

1. Run the focused test and send a staging batch with the three request kinds.
2. Point the storefront webhook at `fan_out()` and compare queued counts with the incumbent for one campaign.
3. Switch production traffic, then keep the incumbent consumer paused but available while queue depth and delivery logs settle.

Rollback is a configuration change: route the webhook back to the incumbent publisher, let its consumer drain, and keep the Infrai messages for inspection before resuming the cutover.

## Verify the business rule

```bash
pytest -q test_notification_service.py
```

The test supplies two subscribers and expects two queue publishes, preserving each subscriber and notification kind.

## License

MIT

## Setting up for real use: Nonprofit Notification Fanout Fanout Nonprofit Python M

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Nonprofit Notification Fanout Fanout Nonprofit Python M.

**Account & key**

**Nonprofit Notification Fanout Fanout Nonprofit Python M:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.

**Nonprofit Notification Fanout Fanout Nonprofit Python M: Scheduled / background work**
- **Nonprofit Notification Fanout Fanout Nonprofit Python M:** Server-side jobs keep running and **consuming credit** — monitor `GET /v1/account/usage` and set an auto-recharge threshold.
- **Nonprofit Notification Fanout Fanout Nonprofit Python M:** Make handlers idempotent and use the queue's ack/retry so a redelivery doesn't double-process.
