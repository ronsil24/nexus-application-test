# src/core/security.py

import os
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from src.core.exceptions import UnauthorizedError

# FastAPI's built-in tool to read the "Authorization: Bearer <token>" header
security_scheme = HTTPBearer(auto_error=False)

# The reseller token comes from the environment so no secrets need to be committed.
RESELLER_API_TOKEN = os.getenv("RESELLER_API_TOKEN")

def validate_bearer_token(credentials: HTTPAuthorizationCredentials = Depends(security_scheme)):
    """
    Validates the incoming Bearer token.
    If the token is missing or invalid, it automatically rejects the request with HTTP 401.
    """
    if not credentials or credentials.credentials != RESELLER_API_TOKEN:
        raise UnauthorizedError()
    return credentials.credentials
