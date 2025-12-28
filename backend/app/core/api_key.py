import os
from fastapi import Security, HTTPException, status
from fastapi.security.api_key import APIKeyHeader

API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

def get_api_key(api_key_header: str = Security(api_key_header)):
    """
    Validates the X-API-Key header.
    If API_KEY is set in environment, it must match.
    If not set, it allows access (for local dev).
    """
    required_key = os.environ.get("API_KEY")
    
    # If no key is configured in env, we allow access (dev mode)
    if not required_key:
        return None
        
    if api_key_header == required_key:
        return api_key_header
    
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Could not validate API key",
    )
