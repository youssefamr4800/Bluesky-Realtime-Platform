import asyncio
import logging

from bluesky_realtime_platform.config.settings import settings
from bluesky_realtime_platform.ingestion.jetstream import JetstreamClient
from bluesky_realtime_platform.ingestion.producer import KafkaProducerClient
from bluesky_realtime_platform.ingestion.service import IngestionService


def main() -> None:
    """Application entry point."""
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    logger = logging.getLogger(__name__)

    bootstrap_servers = settings.kafka_bootstrap_servers

    if not bootstrap_servers:
        raise RuntimeError(
            "KAFKA_BOOTSTRAP_SERVERS must be configured before starting."
        )

    jetstream_client = JetstreamClient()

    kafka_producer = KafkaProducerClient(
        bootstrap_servers=bootstrap_servers,
        region=settings.aws_region,
    )

    ingestion_service = IngestionService(
        event_source=jetstream_client,
        event_sink=kafka_producer,
    )

    logger.info("Starting Bluesky Real-Time Ingestion Platform.")

    try:
        asyncio.run(ingestion_service.run())
    except KeyboardInterrupt:
        logger.info("Application interrupted by user.")
