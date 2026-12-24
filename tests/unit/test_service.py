from collections.abc import AsyncIterator
from typing import Any

import pytest

from bluesky_realtime_platform.ingestion.service import IngestionService


class FakeEventSource:
    def __init__(self, events: list[dict[str, Any]]) -> None:
        self.events = events

    async def stream_events(self) -> AsyncIterator[dict[str, Any]]:
        for event in self.events:
            yield event


class FakeEventSink:
    def __init__(self, fail: bool = False) -> None:
        self.published_events: list[dict[str, Any]] = []
        self.closed = False
        self.fail = fail

    async def publish_event(self, event: dict[str, Any]) -> None:
        if self.fail:
            raise RuntimeError("Kafka unavailable")

        self.published_events.append(event)

    def close(self) -> None:
        self.closed = True


@pytest.mark.asyncio
async def test_service_publishes_all_events() -> None:
    events = [
        {"did": "did:example:1"},
        {"did": "did:example:2"},
        {"did": "did:example:3"},
    ]

    source = FakeEventSource(events)
    sink = FakeEventSink()

    service = IngestionService(source, sink)

    await service.run()

    assert sink.published_events == events
    assert service.events_processed == 3
    assert sink.closed is True


@pytest.mark.asyncio
async def test_service_closes_sink_after_publishing_failure() -> None:
    source = FakeEventSource([{"did": "did:example:1"}])
    sink = FakeEventSink(fail=True)

    service = IngestionService(source, sink)

    with pytest.raises(RuntimeError, match="Kafka unavailable"):
        await service.run()

    assert service.events_processed == 0
    assert sink.closed is True


@pytest.mark.asyncio
async def test_service_handles_empty_stream() -> None:
    source = FakeEventSource([])
    sink = FakeEventSink()

    service = IngestionService(source, sink)

    await service.run()

    assert service.events_processed == 0
    assert sink.closed is True
