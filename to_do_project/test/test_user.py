from starlette.status import HTTP_200_OK

from .utils import *
from ..routers.users import get_db, get_current_user
from fastapi import status

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_return_user(test_user):
    response = client.get("/user/user_info")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["email"] == "rod@gmail.com"
    assert response.json()["name"] == "Rod"
    assert response.json()["lastname"] == "Fav"
    assert response.json()["role"] == "admin"
    assert response.json()["phone_number"] == "12345"

def test_change_password(test_user):
    response = client.put("/user/change_password", json={"old_password": "qwerty",
                                                         "new_password": "1234567"})

    assert response.status_code == status.HTTP_204_NO_CONTENT

def test_change_password_invalid(test_user):
    response = client.put("/user/change_password", json={"old_password": "wrong_one",
                                                         "new_password": "qwerty"})
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json() == {"detail": "Error on password change"}

def test_change_phone_number(test_user):
    response= client.put("user/change_number", json = {"old_phone_number":"12345",
                                                       "new_phone_number": "65432"})

    assert response.status_code == status.HTTP_204_NO_CONTENT

def test_change_phone_number_invalid(test_user):
    response = client.put("user/change_number", json={"old_phone_number": "234674",
                                                      "new_phone_number": "65432"})

    assert response.status_code == 404
    assert response.json() == {"detail": "Not found"}
