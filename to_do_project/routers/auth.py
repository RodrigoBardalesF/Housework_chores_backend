from datetime import timedelta, timezone, datetime
from http.client import HTTPException
from fastapi import  APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from pydantic import BaseModel
from ..models import Users
from passlib.context import CryptContext
from ..database import SessionLocal
from typing import Annotated
from sqlalchemy.orm import Session
from starlette import status
from jose import jwt, JWTError

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
)

SECRET_KEY= 'e3b93e24aeca516c8576c0c020f7f8cefd81ab1d0b8d7520c6f49b43f6ae2693'
ALGORITHM = 'HS256'

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/token")

class CreateUserRequest(BaseModel):
    email: str
    name: str
    lastname: str
    password: str
    role: str
    phone_number: str

class Token(BaseModel):
    access_token: str
    token_type: str

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

def authenticate_user(username:str, password:str, db):
    user = db.query(Users).filter(Users.name == username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password, user.password):
        return False
    return user

def create_access_token(name: str, user_id : int, role: str, expires_delta: timedelta):
    encode = {"sub": name, "id":user_id, "role": role}
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({ 'exp' : expires })
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

async  def get_current_user(token: Annotated[str, Depends(oauth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("id")
        user_role: str = payload.get("role")
        if username is None:
            raise HTTPException(status_code = 401, detail = "Could not validate credentials")
        return {"username": username, "id": user_id, "role": user_role}
    except JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def create_user(db: db_dependency, create_user: CreateUserRequest):
    print(create_user)

    create_user_model = Users(
        email = create_user.email,
        name = create_user.name,
        lastname = create_user.lastname,
        password=bcrypt_context.hash(create_user.password),
        is_active=True,
        role = create_user.role,
        phone_number= create_user.phone_number
    )
    db.add(create_user_model)
    db.commit()

@router.post("/token", response_model=Token)
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db:db_dependency):
    print(f"=== LOGIN ATTEMPT ===")
    #print(f"Username: '{form_data.username}'")
    #print(f"Password: '{form_data.password}'")
    #print(f"Username type: {type(form_data.username)}")
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(status_code=401, detail="Could not validate user")
    #print(f"✅ User authenticated: {user.email}")
    token = create_access_token(user.name, user.id, user.role, timedelta(hours=7))
    return {"access_token": token, "token_type": "bearer"}