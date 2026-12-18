from notification_service import NotificationRequest, fan_out


class FakeQueue:
    def __init__(self):
        self.calls = []

    def publish(self, payload, message_key):
        self.calls.append((payload, message_key))
        return {"queued": True}


def test_fan_out_keeps_each_subscriber_and_kind_distinct():
    queue = FakeQueue()
    requests = [
        NotificationRequest("d1", "donor_receipt", "gift-1", "a@example.org"),
        NotificationRequest("v2", "volunteer_reminder", "shift-1", "b@example.org"),
    ]
    result = fan_out(requests, queue)
    assert len(queue.calls) == 2
    assert queue.calls[0][0]["kind"] == "donor_receipt"
    assert queue.calls[1][0]["subscriber_id"] == "v2"
    assert result[0]["result"]["queued"] is True
