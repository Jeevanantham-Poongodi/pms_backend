"""Verifies Supabase access tokens and returns the signed-in user.

`current_user` is a FastAPI dependency: add `user: CurrentUser = Depends(current_user)` to a route
to require sign-in. Application-specific data about the user (memberships, roles, permissions)
is not loaded here; add it when a feature needs it.
"""

from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

import jwt
from fastapi import Depends, Request

from app.core.config import Settings, get_settings
from app.core.errors import AppError


@dataclass(frozen=True)
class CurrentUser:
    user_id: str
    claims: dict[str, Any] = field(repr=False, compare=False)


@lru_cache
def _jwks_client(url: str) -> jwt.PyJWKClient:
    return jwt.PyJWKClient(url, cache_keys=True, lifespan=600)


def verify_token(token: str, settings: Settings) -> dict[str, Any]:
    if not settings.supabase_url:
        raise AppError(503, "AUTH_NOT_CONFIGURED", "Sign-in is not configured on the server.")
    options = {"require": ["exp", "sub", "aud", "iss"]}
    try:
        if settings.supabase_jwt_mode == "secret":
            if not settings.supabase_jwt_secret:
                raise AppError(
                    503, "AUTH_NOT_CONFIGURED", "Sign-in is not configured on the server."
                )
            key: Any = settings.supabase_jwt_secret
            algorithms = ["HS256"]
        else:
            jwks_url = f"{settings.jwt_issuer}/.well-known/jwks.json"
            key = _jwks_client(jwks_url).get_signing_key_from_jwt(token).key
            algorithms = ["RS256", "ES256"]
        return jwt.decode(
            token,
            key,
            algorithms=algorithms,
            audience=settings.supabase_jwt_audience,
            issuer=settings.jwt_issuer,
            options=options,
        )
    except AppError:
        raise
    except jwt.ExpiredSignatureError as exc:
        raise AppError(401, "UNAUTHENTICATED", "Your session has expired. Sign in again.") from exc
    except jwt.PyJWKClientConnectionError as exc:
        raise AppError(503, "AUTH_UNAVAILABLE", "Sign-in service is unreachable.") from exc
    except jwt.PyJWTError as exc:
        raise AppError(401, "UNAUTHENTICATED", "Sign-in is not valid.") from exc


def bearer_token(request: Request) -> str:
    header = request.headers.get("authorization", "")
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise AppError(401, "UNAUTHENTICATED", "Sign in to continue.")
    return token


def current_user(request: Request, settings: Settings = Depends(get_settings)) -> CurrentUser:
    claims = verify_token(bearer_token(request), settings)
    return CurrentUser(user_id=str(claims["sub"]), claims=claims)
