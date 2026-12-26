"""rqlite connector using HTTP API via requests."""

import os

import requests


def connect() -> str:
    """Connect to rqlite and return the base URL.

    Environment variables:
        RQLITE_HOST: rqlite server hostname (default: localhost)
        RQLITE_PORT: rqlite HTTP port (default: 4001)
    """
    host = os.environ.get('RQLITE_HOST', 'localhost')
    port = os.environ.get('RQLITE_PORT', '4001')
    return f"http://{host}:{port}"


def query(url: str, sql: str, timeout: float = 30.0) -> dict:
    """Execute a SQL query against rqlite.

    Args:
        url: Base URL returned by connect().
        sql: SQL statement to execute.
        timeout: Request timeout in seconds (default: 30).
    """
    response = requests.post(f"{url}/db/query", json=[[sql]], timeout=timeout)
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    try:
        url = connect()
        result = query(url, "SELECT 1")
        print(f"rqlite connected. Result: {result}")
    except Exception as e:
        raise SystemExit(f"Failed to connect to rqlite: {e}") from e
