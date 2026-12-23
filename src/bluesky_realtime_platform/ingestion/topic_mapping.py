TOPIC_MAPPING: dict[str, str] = {
    "app.bsky.feed.post": "bluesky.posts",
    "app.bsky.feed.like": "bluesky.likes",
    "app.bsky.feed.repost": "bluesky.reposts",
    "app.bsky.graph.follow": "bluesky.follows",
}


def get_kafka_topic(collection: str) -> str | None:
    """Return the Kafka topic associated with a Bluesky collection."""
    return TOPIC_MAPPING.get(collection)
