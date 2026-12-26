import asyncio
import json
import statistics
import time
from pathlib import Path
from urllib.parse import urlencode

from websockets.asyncio.client import connect

JETSTREAM_URL = (
    "wss://jetstream.us-east.bsky.network/"
    "xrpc/network.bsky.jetstream.subscribeEvents"
)

COLLECTIONS = [
    "app.bsky.feed.post",
    "app.bsky.feed.like",
    "app.bsky.feed.repost",
    "app.bsky.graph.follow",
]

DURATION_SECONDS = 60
OUTPUT_FILE = Path("events.jsonl")


def build_url() -> str:
    params = [
        ("collections", collection) for collection in COLLECTIONS
    ]
    params.append(("kinds", "commit"))

    return f"{JETSTREAM_URL}?{urlencode(params)}"


async def capture() -> None:
    event_sizes = []
    event_count = 0
    start = time.monotonic()
    deadline = start + DURATION_SECONDS

    print(f"Connecting to Jetstream for {DURATION_SECONDS} seconds...")

    async with connect(
        build_url(),
        subprotocols=["xrpc.v1.json"],
        ping_interval=20,
        ping_timeout=20,
    ) as websocket:
        with OUTPUT_FILE.open("w", encoding="utf-8") as output:
            while time.monotonic() < deadline:
                remaining = deadline - time.monotonic()

                try:
                    raw_message = await asyncio.wait_for(
                        websocket.recv(),
                        timeout=remaining,
                    )
                except TimeoutError:
                    break

                if isinstance(raw_message, bytes):
                    raw_message = raw_message.decode("utf-8")

                event = json.loads(raw_message)

                if not isinstance(event, dict):
                    continue

                payload = event.get("payload")

                if not isinstance(payload, dict):
                    continue

                if payload.get("collection") not in COLLECTIONS:
                    continue

                serialized = json.dumps(
                    event,
                    separators=(",", ":"),
                    ensure_ascii=False,
                )

                output.write(serialized + "\n")

                event_sizes.append(
                    len(serialized.encode("utf-8"))
                )
                event_count += 1

                if event_count % 1000 == 0:
                    print(f"Captured {event_count:,} events...")

    elapsed = time.monotonic() - start

    if not event_sizes:
        print("No events captured.")
        return

    total_bytes = sum(event_sizes)

    print("\n========== Benchmark Results ==========")
    print(f"Duration:             {elapsed:.2f} seconds")
    print(f"Total events:         {event_count:,}")
    print(f"Events/sec:           {event_count / elapsed:.2f}")
    print(f"Total data:           {total_bytes / 1024 / 1024:.2f} MB")
    print(f"Average event size:   {statistics.mean(event_sizes):,.0f} bytes")
    print(f"Median event size:    {statistics.median(event_sizes):,.0f} bytes")
    print(f"Maximum event size:   {max(event_sizes):,} bytes")
    print(f"Incoming throughput:  {total_bytes / elapsed / 1024:.2f} KB/s")
    print(f"Saved sample:         {OUTPUT_FILE}")


if __name__ == "__main__":
    asyncio.run(capture())