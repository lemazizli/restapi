"""Token authentication dependency for protected endpoints."""

import os
import secrets

from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader

# APIKeyHeader registers X-Token as a security scheme, so Swagger UI (/docs)
# shows an "Authorize" button where the token can be entered once for all endpoints.
api_key_header: APIKeyHeader = APIKeyHeader(
    name="X-Token",
    auto_error=False,
    description="API token. Default: secret-token-123 (override with the API_TOKEN env var).",
)


def get_expected_token() -> str:
    """Read the expected token from the environment, with a development default."""
    return os.getenv("API_TOKEN", "secret-token-123")


async def verify_token(x_token: str | None = Depends(api_key_header)) -> str:
    """Reject the request with 401 unless X-Token matches the expected token."""
    expected_token: str = get_expected_token()
    if x_token is None or not secrets.compare_digest(
        x_token.encode("utf-8"), expected_token.encode("utf-8")
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-Token header",
        )
    return x_token
