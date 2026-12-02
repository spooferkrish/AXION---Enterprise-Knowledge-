from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import Mock

import jwt
import pytest
from app.core import security
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import HTTPException

key = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def token(**overrides):
    claims = {
        "sub": "person",
        "iss": security.settings().oidc_issuer,
        "aud": "axion-api",
        "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
    }
    return jwt.encode(claims | overrides, key, algorithm="RS256")


def test_valid_signed_access_token(monkeypatch):
    monkeypatch.setattr(
        security,
        "jwks",
        lambda: Mock(get_signing_key_from_jwt=lambda _: SimpleNamespace(key=key.public_key())),
    )
    assert security.validate_token(token())["sub"] == "person"


@pytest.mark.parametrize("overrides", [{"aud": "wrong"}, {"iss": "wrong"}, {"exp": 0}])
def test_invalid_claims_rejected(monkeypatch, overrides):
    monkeypatch.setattr(
        security,
        "jwks",
        lambda: Mock(get_signing_key_from_jwt=lambda _: SimpleNamespace(key=key.public_key())),
    )
    with pytest.raises(HTTPException) as error:
        security.validate_token(token(**overrides))
    assert error.value.status_code == 401
