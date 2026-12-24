from typing import Any

import pytest

from bluesky_realtime_platform.ingestion.producer import KafkaProducerClient


class FakeMessage:
    def topic(self) -> str:
        return "bluesky.posts"

    def partition(self) -> int:
        return 0

    def offset(self) -> int:
        return 1


class FakeProducer:
    def __init__(self, delivery_error: Any = None) -> None:
        self.delivery_error = delivery_error
        self.callback: Any = None
        self.published: dict[str, Any] = {}

    def produce(self, **kwargs: Any) -> None:
        self.published = kwargs
        self.callback = kwargs["on_delivery"]

    def poll(self, timeout: float) -> None:
        if self.callback is not None:
            self.callback(self.delivery_error, FakeMessage())
            self.callback = None

    def flush(self, timeout: float) -> int:
        return 0


def create_test_event() -> dict[str, Any]:
    """Create a representative Jetstream v2 commit event."""
    return {
        "$type": "message",
        "payload": {
            "$type": "network.bsky.jetstream.subscribeEvents#commit",
            "did": "did:example:123",
            "seq": 123456,
            "operation": "create",
            "collection": "app.bsky.feed.post",
            "record": {
                "$type": "app.bsky.feed.post",
                "text": "Hello Bluesky!",
            },
        },
    }


@pytest.mark.asyncio
async def test_publish_event_successfully() -> None:
    fake_producer = FakeProducer()
    client = KafkaProducerClient(
        bootstrap_servers="unused:9098",
        producer=fake_producer,  # type: ignore[arg-type]
    )

    event = create_test_event()

    await client.publish_event(event)

    assert fake_producer.published["topic"] == "bluesky.posts"
    assert fake_producer.published["key"] == b"did:example:123"
    assert fake_producer.published["value"] is not None


@pytest.mark.asyncio
async def test_publish_event_raises_on_delivery_failure() -> None:
    fake_producer = FakeProducer(delivery_error="Broker unavailable")
    client = KafkaProducerClient(
        bootstrap_servers="unused:9098",
        producer=fake_producer,  # type: ignore[arg-type]
    )

    event = create_test_event()

    with pytest.raises(RuntimeError, match="Kafka delivery failed"):
        await client.publish_event(event)


def test_close_flushes_pending_messages() -> None:
    fake_producer = FakeProducer()
    client = KafkaProducerClient(
        bootstrap_servers="unused:9098",
        producer=fake_producer,  # type: ignore[arg-type]
    )

    client.close()


def test_close_raises_when_messages_remain() -> None:
    class UnflushedProducer(FakeProducer):
        def flush(self, timeout: float) -> int:
            return 2

    fake_producer = UnflushedProducer()
    client = KafkaProducerClient(
        bootstrap_servers="unused:9098",
        producer=fake_producer,  # type: ignore[arg-type]
    )

    with pytest.raises(TimeoutError, match="2 Kafka messages"):
        client.close()
