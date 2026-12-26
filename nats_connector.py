"""NATS connector using the nats-py async client."""

import asyncio
import os

import nats


def connect() -> nats.NATS:
    """Connect to NATS and return the client.

    The nats-py client is async. This function runs the connection on a
    dedicated event loop and stashes that loop on the returned client (as
    ``_connector_loop``) so callers can run subsequent async operations
    (publish, subscribe, close) on the *same* loop the client is bound to.
    Closing the client from a different loop (e.g. a fresh ``asyncio.run()``)
    can raise "attached to a different loop" errors.

    Environment Variables:
        NATS_URL: NATS server URL (default: nats://localhost:4222)

    Returns:
        A connected NATS client with a ``_connector_loop`` attribute.
    """
    url = os.environ.get("NATS_URL", "nats://localhost:4222")
    loop = asyncio.new_event_loop()
    nc = loop.run_until_complete(nats.connect(url))
    # Bind the loop to the client so later async calls use the same loop.
    nc._connector_loop = loop
    return nc


if __name__ == "__main__":
    try:
        nc = connect()
        loop = nc._connector_loop
        print(f"NATS connected. Client ID: {nc.client_id}")
        try:
            loop.run_until_complete(nc.close())
        finally:
            loop.close()
    except Exception as e:
        raise SystemExit(f"Failed to connect to NATS: {e}") from e
