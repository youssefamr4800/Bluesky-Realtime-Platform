from urllib.parse import parse_qs, urlparse

from bluesky_realtime_platform.ingestion.jetstream import (
    build_subscription_url,
    decode_event,
)


def test_build_subscription_url() -> None:
    url = build_subscription_url("wss://example.com/subscribe")

    parsed_url = urlparse(url)
    params = parse_qs(parsed_url.query)

    assert parsed_url.scheme == "wss"
    assert params["collections"] == [
        "app.bsky.feed.post",
        "app.bsky.feed.like",
        "app.bsky.feed.repost",
        "app.bsky.graph.follow",
    ]
    assert params["kinds"] == ["commit"]


def test_decode_valid_event() -> None:
    raw_message = (
        '{"$type": "network.bsky.jetstream.subscribeEvents#commit", '
        '"payload": {"did": "did:example:123"}}'
    )

    event = decode_event(raw_message)

    assert event is not None
    assert event["payload"]["did"] == "did:example:123"


def test_decode_invalid_json() -> None:
    assert decode_event("{invalid json}") is None


def test_decode_non_object_json() -> None:
    assert decode_event('["not", "an", "object"]') is None
