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


def test_get_topic_for_post_event() -> None:
    event = {
        "did": "did:example:123",
        "commit": {"collection": "app.bsky.feed.post"},
    }

    assert get_topic_for_event(event) == "bluesky.posts"


def test_get_topic_for_wrapped_event() -> None:
    event = {
        "payload": {
            "did": "did:example:123",
            "commit": {"collection": "app.bsky.feed.like"},
        }
    }

    assert get_topic_for_event(event) == "bluesky.likes"


def test_unknown_event_collection_raises_error() -> None:
    event = {
        "commit": {"collection": "app.bsky.unknown"},
    }

    with pytest.raises(ValueError, match="Unsupported Bluesky collection"):
        get_topic_for_event(event)


def test_missing_commit_raises_error() -> None:
    with pytest.raises(ValueError, match="missing its commit"):
        get_topic_for_event({"did": "did:example:123"})
