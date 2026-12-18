import argparse
from dataclasses import dataclass
from typing import Literal

import infrai_client

# Calls read naturally at the boundary: queue_api.publish(...).


@dataclass(frozen=True)
class NotificationRequest:
    subscriber_id: str
    kind: Literal["donor_receipt", "volunteer_reminder", "campaign_report"]
    reference: str
    email: str


def notification_payload(request: NotificationRequest) -> dict:
    return {
        "subscriber_id": request.subscriber_id,
        "kind": request.kind,
        "reference": request.reference,
        "email": request.email,
    }


def fan_out(requests: list[NotificationRequest], client: object | None = None) -> list[dict]:
    """Publish one durable queue message per subscriber."""
    queue = client or infrai_client.queue_api
    sent = []
    for request in requests:
        message_key = f"{request.kind}:{request.subscriber_id}:{request.reference}"
        result = queue.publish(notification_payload(request), message_key)
        sent.append({"subscriber_id": request.subscriber_id, "result": result})
    return sent


def consume_batch(max_messages: int = 20, visibility_timeout: int = 60) -> dict:
    return infrai_client.queue_api.consume(max_messages, visibility_timeout)


def ack_message(message_id: str) -> dict:
    return infrai_client.queue_api.ack(message_id)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Publish three example notifications")
    parser.add_argument("--recipient", required=True, help="Email recipient for the demo batch")
    args = parser.parse_args()
    batch = [
        NotificationRequest("donor-104", "donor_receipt", "gift-2026-09", args.recipient),
        NotificationRequest("vol-22", "volunteer_reminder", "shift-2026-09-12", args.recipient),
        NotificationRequest("board-7", "campaign_report", "appeal-summer", args.recipient),
    ]
    print(fan_out(batch))
