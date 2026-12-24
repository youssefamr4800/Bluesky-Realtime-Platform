import asyncio
import json
import logging
from typing import Any

from aws_msk_iam_sasl_signer import MSKAuthTokenProvider
from confluent_kafka import Producer

from bluesky_realtime_platform.config.settings import settings
from bluesky_realtime_platform.ingestion.topic_mapping import get_topic_for_event

logger = logging.getLogger(__name__)


class KafkaProducerClient:
    """Publish Bluesky events to Amazon MSK using IAM authentication."""

    def __init__(
        self,
        bootstrap_servers: str,
        region: str = settings.aws_region,
        producer: Producer | None = None,
    ) -> None:
        self.region = region

        if producer is not None:
            self._producer = producer
            return

        self._producer = Producer(
            {
                "bootstrap.servers": bootstrap_servers,
                "client.id": "bluesky-realtime-ingestion",
                "security.protocol": "SASL_SSL",
                "sasl.mechanisms": "OAUTHBEARER",
                "oauth_cb": self._oauth_callback,
                "enable.idempotence": True,
                "acks": "all",
                "compression.type": "snappy",
                "linger.ms": 20,
                "message.timeout.ms": 30000,
            }
        )

        logger.info("Kafka producer initialized.")

    def _oauth_callback(self, _: str) -> tuple[str, float]:
        """Generate an MSK IAM authentication token."""
        token, expiry_ms = MSKAuthTokenProvider.generate_auth_token(self.region)
        return token, expiry_ms / 1000

    async def publish_event(self, event: dict[str, Any]) -> None:
        """Publish a Jetstream v2 event and wait for delivery confirmation."""
        topic = get_topic_for_event(event)

        payload = event["payload"]
        did = payload.get("did")
        message_key = did.encode("utf-8") if isinstance(did, str) else None

        message_value = json.dumps(
            event,
            separators=(",", ":"),
        ).encode("utf-8")

        loop = asyncio.get_running_loop()
        delivery_future: asyncio.Future[None] = loop.create_future()

        def on_delivery(err: Any, message: Any) -> None:
            if delivery_future.done():
                return

            if err is not None:
                delivery_future.set_exception(
                    RuntimeError(f"Kafka delivery failed: {err}")
                )
                return

            logger.debug(
                "Delivered event to %s [partition=%s, offset=%s]",
                message.topic(),
                message.partition(),
                message.offset(),
            )
            delivery_future.set_result(None)

        while True:
            try:
                self._producer.produce(
                    topic=topic,
                    key=message_key,
                    value=message_value,
                    on_delivery=on_delivery,
                )
                break

            except BufferError:
                logger.warning("Kafka producer queue is full.")
                self._producer.poll(0.1)
                await asyncio.sleep(0)

        while not delivery_future.done():
            self._producer.poll(0)
            await asyncio.sleep(0.01)

        await delivery_future

    def close(self, timeout: float = 10.0) -> None:
        """Flush pending messages before shutting down."""
        remaining = self._producer.flush(timeout)

        if remaining:
            raise TimeoutError(f"Failed to deliver {remaining} Kafka messages.")

        logger.info("Kafka producer closed successfully.")
