from fastapi import APIRouter, Depends, Path, HTTPException
from pydantic import BaseModel, Field
from ..models import Todos, Users
from ..database import SessionLocal
from typing import Annotated
from sqlalchemy.orm import Session
from starlette import status
from .auth import get_current_user
from passlib.context import CryptContext

router = APIRouter(
    prefix="/user",
    tags=["user"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class UserVerification(BaseModel):
    old_password: str = Field(description="Old password")
    new_password: str = Field(min_length=6, description="New password")

class UserPhoneNumberRequest(BaseModel):
    old_phone_number: str = Field(min_length=5)
    new_phone_number: str = Field(min_length=5)


@router.get("/user_info", status_code=status.HTTP_200_OK)
async def get_user_info(user: user_dependency, db:db_dependency):
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized user")
    model = db.query(Users).filter(Users.id == user.get("id")).first()
    return model

@router.put("/change_password", status_code = status.HTTP_204_NO_CONTENT)
async def change_password(user: user_dependency, db:db_dependency, create_request: UserVerification):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication failed")
    user_model = db.query(Users).filter(Users.id == user.get("id")).first()
    if not bcrypt_context.verify(create_request.old_password, user_model.password):
        raise HTTPException(status_code=401, detail="Error on password change")
    user_model.password = bcrypt_context.hash(create_request.new_password)
    db.add(user_model)
    db.commit()
    return

@router.put("/change_number", status_code=status.HTTP_204_NO_CONTENT)
async def change_number(user: user_dependency, db:db_dependency, number_request: UserPhoneNumberRequest):
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized user")
    user_model = db.query(Users).filter(Users.id == user.get("id")).first()
    verify_number = user_model.phone_number == number_request.old_phone_number
    if not verify_number:
        raise HTTPException(status_code=404, detail="Not found")
    user_model.phone_number = number_request.new_phone_number
    db.add(user_model)
    db.commit()
    #Teacher Roby has a different solution check lesson 156 for the solution