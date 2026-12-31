import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer = HTTPBearer(auto_error=False)


def secret():
    value = os.getenv("JWT_SECRET", "")
    if len(value) < 32:
        raise HTTPException(503, "Authentication not configured")
    return value


def login(username, password):
    for role in ("admin", "analyst"):
        expected = os.getenv("AIFLOW_" + role.upper() + "_PASSWORD", "")
        if (
            expected
            and secrets.compare_digest(username.encode(), role.encode())
            and secrets.compare_digest(password.encode(), expected.encode())
        ):
            return jwt.encode(
                {
                    "sub": role,
                    "role": role,
                    "exp": datetime.now(timezone.utc) + timedelta(hours=1),
                },
                secret(),
                algorithm="HS256",
            )
    raise HTTPException(401, "Invalid credentials")


def identity(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if not credentials:
        raise HTTPException(401, "Authentication required")
    try:
        claims = jwt.decode(
            credentials.credentials,
            secret(),
            algorithms=["HS256"],
            options={"require": ["exp", "sub", "role"]},
        )
        if claims["role"] not in ("admin", "analyst"):
            raise HTTPException(403, "Invalid role")
        return claims
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid token")


def admin(user=Depends(identity)):
    if user["role"] != "admin":
        raise HTTPException(403, "Admin role required")
    return user
