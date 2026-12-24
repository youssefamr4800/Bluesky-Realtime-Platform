from typing import Any

TOPIC_MAPPING: dict[str, str] = {
    "app.bsky.feed.post": "bluesky.posts",
    "app.bsky.feed.like": "bluesky.likes",
    "app.bsky.feed.repost": "bluesky.reposts",
    "app.bsky.graph.follow": "bluesky.follows",
}


def get_kafka_topic(collection: str) -> str | None:
    """Return the Kafka topic associated with a Bluesky collection."""
    return TOPIC_MAPPING.get(collection)


def get_topic_for_event(event: dict[str, Any]) -> str:
    """Extract the collection from a Jetstream v2 message and return its Kafka topic."""
    payload = event.get("payload")

    if not isinstance(payload, dict):
        raise ValueError("Event is missing its payload object.")

    collection = payload.get("collection")

    if not isinstance(collection, str):
        raise ValueError("Event payload is missing its collection.")

    topic = get_kafka_topic(collection)

    if topic is None:
        raise ValueError(f"Unsupported Bluesky collection: {collection}")

    return topic
