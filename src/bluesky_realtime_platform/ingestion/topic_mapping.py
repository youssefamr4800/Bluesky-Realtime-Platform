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
    """Extract an event's collection and return its Kafka topic."""
    payload = event.get("payload", event)

    if not isinstance(payload, dict):
        raise ValueError("Event payload must be a JSON object.")

    commit = payload.get("commit")

    if not isinstance(commit, dict):
        raise ValueError("Event is missing its commit object.")

    collection = commit.get("collection")

    if not isinstance(collection, str):
        raise ValueError("Event commit is missing its collection.")

    topic = get_kafka_topic(collection)

    if topic is None:
        raise ValueError(f"Unsupported Bluesky collection: {collection}")

    return topic
