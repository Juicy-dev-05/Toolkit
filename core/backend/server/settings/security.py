"""Security settings for the Toolkit backend."""

import secrets


def generate_token():
    """Generate a simple local token."""
    return secrets.token_hex(16)


LOCAL_DEV_TOKEN = generate_token()
