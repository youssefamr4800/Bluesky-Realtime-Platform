from unittest.mock import MagicMock, patch

import pytest

from bluesky_realtime_platform import main


def test_main_requires_kafka_bootstrap_servers() -> None:
    with (
        patch(
            "bluesky_realtime_platform.settings.kafka_bootstrap_servers",
            None,
        ),
        pytest.raises(RuntimeError, match="KAFKA_BOOTSTRAP_SERVERS"),
    ):
        main()


@patch("bluesky_realtime_platform.asyncio.run")
@patch("bluesky_realtime_platform.IngestionService")
@patch("bluesky_realtime_platform.KafkaProducerClient")
@patch("bluesky_realtime_platform.JetstreamClient")
def test_main_initializes_ingestion_components(
    mock_jetstream: MagicMock,
    mock_producer: MagicMock,
    mock_service: MagicMock,
    mock_asyncio_run: MagicMock,
) -> None:
    with patch(
        "bluesky_realtime_platform.settings.kafka_bootstrap_servers",
        "localhost:9098",
    ):
        main()

    mock_jetstream.assert_called_once()
    mock_producer.assert_called_once()
    mock_service.assert_called_once()
    mock_asyncio_run.assert_called_once()
