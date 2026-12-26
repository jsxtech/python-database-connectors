"""Turso connector using requests."""

import os

import requests


def connect() -> dict:
    """Connect to Turso and return configuration dict.

    Environment variables:
        TURSO_URL: Turso database URL (e.g., https://<database>.turso.io)
        TURSO_TOKEN: Authentication token
    """
    return {
        "url": os.environ.get('TURSO_URL', 'https://<database>.turso.io'),
        "token": os.environ.get('TURSO_TOKEN', '<auth-token>')
    }


def query(config: dict, sql: str, timeout: float = 30.0) -> dict:
    """Execute a SQL query against Turso.

    Args:
        config: Configuration dict returned by connect().
        sql: SQL statement to execute.
        timeout: Request timeout in seconds (default: 30).
    """
    headers = {"Authorization": f"Bearer {config['token']}"}
    response = requests.post(
        config["url"],
        headers=headers,
        json={"statements": [sql]},
        timeout=timeout,
    )
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    try:
        config = connect()
        result = query(config, "SELECT 1")
        print(f"Turso connected. Result: {result}")
    except Exception as e:
        raise SystemExit(f"Error connecting to Turso: {e}") from e
