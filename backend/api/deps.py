from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader

from backend.config import settings

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(api_key: str | None = Security(api_key_header)) -> str:
    """Verify API key from header."""
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key required",
        )
    # In production, check against database; here use secret_key as master key
    if api_key != settings.secret_key:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API Key",
        )
    return api_key


async def optional_auth(api_key: str | None = Security(api_key_header)) -> str | None:
    """Optional auth - returns key if valid, None otherwise."""
    if api_key and api_key == settings.secret_key:
        return api_key
    return None
