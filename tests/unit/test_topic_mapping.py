import pytest

from bluesky_realtime_platform.ingestion.topic_mapping import (
    get_kafka_topic,
)


@pytest.mark.parametrize(
    ("collection", "expected"),
    [
        ("app.bsky.feed.post", "bluesky.posts"),
        ("app.bsky.feed.like", "bluesky.likes"),
        ("app.bsky.feed.repost", "bluesky.reposts"),
        ("app.bsky.graph.follow", "bluesky.follows"),
    ],
)
def test_get_kafka_topic(collection: str, expected: str) -> None:
    assert get_kafka_topic(collection) == expected


def test_unknown_collection_returns_none() -> None:
    assert get_kafka_topic("app.bsky.unknown") is None
