import pytest

from bluesky_realtime_platform.ingestion.topic_mapping import (
    get_kafka_topic,
    get_topic_for_event,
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


@pytest.mark.parametrize(
    ("collection", "operation", "expected"),
    [
        ("app.bsky.feed.post", "create", "bluesky.posts"),
        ("app.bsky.feed.post", "update", "bluesky.posts"),
        ("app.bsky.feed.post", "delete", "bluesky.posts"),
        ("app.bsky.feed.like", "create", "bluesky.likes"),
        ("app.bsky.feed.repost", "create", "bluesky.reposts"),
        ("app.bsky.graph.follow", "create", "bluesky.follows"),
    ],
)
def test_get_topic_for_v2_event(
    collection: str,
    operation: str,
    expected: str,
) -> None:
    event = {
        "$type": "message",
        "payload": {
            "$type": "network.bsky.jetstream.subscribeEvents#commit",
            "did": "did:example:123",
            "seq": 123456,
            "operation": operation,
            "collection": collection,
        },
    }

    assert get_topic_for_event(event) == expected


def test_missing_payload_raises_error() -> None:
    with pytest.raises(ValueError, match="missing its payload"):
        get_topic_for_event({"did": "did:example:123"})


def test_missing_collection_raises_error() -> None:
    event = {
        "$type": "message",
        "payload": {
            "did": "did:example:123",
            "operation": "create",
        },
    }

    with pytest.raises(ValueError, match="missing its collection"):
        get_topic_for_event(event)


def test_unknown_event_collection_raises_error() -> None:
    event = {
        "$type": "message",
        "payload": {
            "collection": "app.bsky.unknown",
        },
    }

    with pytest.raises(ValueError, match="Unsupported Bluesky collection"):
        get_topic_for_event(event)
