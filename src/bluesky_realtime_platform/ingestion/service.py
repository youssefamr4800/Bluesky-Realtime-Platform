import logging
from collections.abc import AsyncIterator
from typing import Any, Protocol

logger = logging.getLogger(__name__)


class EventSource(Protocol):
    """Interface for an asynchronous event source."""

    def stream_events(self) -> AsyncIterator[dict[str, Any]]: ...


class EventSink(Protocol):
    """Interface for an event destination."""

    async def publish_event(self, event: dict[str, Any]) -> None: ...

    def close(self) -> None: ...


class IngestionService:
    """Coordinate streaming events from Jetstream into Kafka."""

    def __init__(
        self,
        event_source: EventSource,
        event_sink: EventSink,
    ) -> None:
        self.event_source = event_source
        self.event_sink = event_sink
        self.events_processed = 0

    async def run(self) -> None:
        """Consume events and publish them to Kafka."""
        logger.info("Starting Bluesky ingestion service.")

        try:
            async for event in self.event_source.stream_events():
                await self.event_sink.publish_event(event)
                self.events_processed += 1

                if self.events_processed % 1000 == 0:
                    logger.info(
                        "Successfully published %s events.",
                        self.events_processed,
                    )

        finally:
            logger.info(
                "Stopping ingestion service. Total published events: %s",
                self.events_processed,
            )
            self.event_sink.close()
