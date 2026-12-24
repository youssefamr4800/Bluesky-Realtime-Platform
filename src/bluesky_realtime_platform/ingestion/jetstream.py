import asyncio
import json
import logging
from collections.abc import AsyncIterator
from json import JSONDecodeError
from typing import Any
from urllib.parse import urlencode

from websockets.asyncio.client import connect
from websockets.exceptions import ConnectionClosed
from websockets.typing import Subprotocol

from bluesky_realtime_platform.config.settings import settings
from bluesky_realtime_platform.ingestion.topic_mapping import TOPIC_MAPPING

logger = logging.getLogger(__name__)


def build_subscription_url(base_url: str) -> str:
    """Build a Jetstream v2 URL for the collections we want."""
    params = urlencode(
        [
            *(("collections", collection) for collection in TOPIC_MAPPING),
            ("kinds", "commit"),
        ]
    )
    separator = "&" if "?" in base_url else "?"
    return f"{base_url}{separator}{params}"


def decode_event(raw_message: str | bytes) -> dict[str, Any] | None:
    """Decode a Jetstream message into a JSON object."""
    try:
        event = json.loads(raw_message)
    except (JSONDecodeError, UnicodeDecodeError):
        logger.warning("Received invalid JSON; skipping message.")
        return None

    if not isinstance(event, dict):
        logger.warning("Received non-object JSON; skipping message.")
        return None

    return event


class JetstreamClient:
    """Connect to Bluesky Jetstream and stream public events."""

    def __init__(
        self,
        url: str = settings.jetstream_url,
        reconnect_delay: float = 5.0,
    ) -> None:
        self.subscription_url = build_subscription_url(url)
        self.reconnect_delay = reconnect_delay

    async def stream_events(self) -> AsyncIterator[dict[str, Any]]:
        """Yield events continuously, reconnecting if the connection drops."""
        while True:
            try:
                logger.info("Connecting to Bluesky Jetstream...")

                async with connect(
                    self.subscription_url,
                    subprotocols=[Subprotocol("xrpc.v1.json")],
                    ping_interval=20,
                    ping_timeout=20,
                    close_timeout=10,
                ) as websocket:
                    logger.info("Connected to Bluesky Jetstream.")

                    async for raw_message in websocket:
                        event = decode_event(raw_message)

                        if event is not None:
                            yield event

                    logger.warning("Jetstream closed the connection.")

            except asyncio.CancelledError:
                logger.info("Jetstream stream cancelled.")
                raise

            except (ConnectionClosed, OSError) as exc:
                logger.warning("Jetstream connection error: %s", exc)

            logger.info("Reconnecting in %s seconds...", self.reconnect_delay)
            await asyncio.sleep(self.reconnect_delay)
