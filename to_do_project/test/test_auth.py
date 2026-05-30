from ..routers.auth import get_current_user, get_db, authenticate_user, create_access_token, SECRET_KEY, ALGORITHM
from fastapi import status
from .utils import *
from jose import jwt
from datetime import datetime, timedelta
import pytest
from fastapi import HTTPException

app.dependency_overrides[get_db] = override_get_db

def test_authenticate_user(test_user):
    db = TestingSessionLocal()
    authenticated_user = authenticate_user(test_user.name, "qwerty", db)
    assert authenticated_user is not None
    assert authenticated_user.name == test_user.name

    non_existent_user = authenticate_user("Wrong_name", "qwerty", db)
    assert non_existent_user is False

    wrong_password = authenticate_user(test_user.name, "ewijhfh", db)
    assert wrong_password is False

def test_create_access_token(test_user):
    username = "user"
    id = 1
    role = "user"
    expires_delta = timedelta(days=1)
    created_token = create_access_token(username, id, role, expires_delta)
    decoded_token = jwt.decode(created_token, SECRET_KEY, algorithms=[ALGORITHM],
                               options={"verify_signature": False})
    assert decoded_token["sub"] == username
    assert decoded_token["id"] == id
    assert decoded_token["role"] == role

@pytest.mark.asyncio
async def test_get_current_user():
    encode = {"sub": "test_user", "id": 1, "role": "admin"}
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)
    user = await get_current_user(token=token)
    assert user == {"username": "test_user", "id": 1, "role": "admin"}

@pytest.mark.asyncio
async def current_user_missing_payload():
    encode = {"role": "admin"}
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

    with pytest.raises(HTTPException) as excinfo:
        await get_current_user(token=token)

    assert excinfo.value.status_code == 401
    assert excinfo.value.detail == "Could not validate user"


