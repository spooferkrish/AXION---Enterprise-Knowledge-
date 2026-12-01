from functools import lru_cache
from typing import Annotated
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from app.core.config import settings
from app.database.context import set_context
from app.database.session import get_session
from app.modules.tenants.models import User

bearer = HTTPBearer(auto_error=False)


@lru_cache
def jwks():
    return jwt.PyJWKClient(settings().oidc_internal_url + "/protocol/openid-connect/certs", timeout=5)


def validate_token(token: str):
    try:
        key = jwks().get_signing_key_from_jwt(token)
        return jwt.decode(token, key.key, algorithms=["RS256"], audience=settings().oidc_audience,
                          issuer=settings().oidc_issuer, options={"require": ["exp", "iss", "aud", "sub"]})
    except jwt.PyJWKClientConnectionError as exc:
        raise HTTPException(503, "Identity provider is temporarily unavailable") from exc
    except jwt.PyJWTError as exc:
        raise HTTPException(401, "Invalid or expired access token", headers={"WWW-Authenticate": "Bearer"}) from exc


def current_user(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
                 session: Annotated[Session, Depends(get_session)]):
    if credentials is None:
        raise HTTPException(401, "Sign in required", headers={"WWW-Authenticate": "Bearer"})
    claims = validate_token(credentials.credentials)
    set_context(session, subject=claims["sub"])
    statement = insert(User).values(subject=claims["sub"], email=claims.get("email", ""))
    statement = statement.on_conflict_do_update(index_elements=[User.subject], set_={"email": claims.get("email", "")}).returning(User)
    user = session.scalar(statement)
    set_context(session, user_id=user.id)
    return user
