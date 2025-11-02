from datetime import datetime, timedelta
from jose import JWTError, jwt
from fastapi import HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext
from dotenv import load_dotenv
import os

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_professional_scheme = OAuth2PasswordBearer(tokenUrl="/api/professional/login")
oauth2_client_scheme = OAuth2PasswordBearer(tokenUrl="/api/client/login")


class Token(BaseModel):
    access_token: str
    token_type: str
    id: int


class TokenData(BaseModel):
    email: EmailStr | None = None
    professional_id: int | None = None
    client_id: int | None = None
    role: str | None = None


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_current_user(
        token: str = Depends(oauth2_professional_scheme),
        scheme: str = "professional"
):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        professional_id: int = payload.get("professional_id")
        client_id: int = payload.get("client_id")
        role: str = payload.get("role")
        if email is None or role is None:
            raise credentials_exception
        if scheme == "professional" and role != "professional":
            raise credentials_exception
        if scheme == "client" and role != "client":
            raise credentials_exception

        token_data = TokenData(
            email=email,
            professional_id=professional_id,
            client_id=client_id,
            role=role
        )
    except JWTError:
        raise credentials_exception
    return token_data


def get_current_professional(token: str = Depends(oauth2_professional_scheme)):
    return get_current_user(token, scheme="professional")


def get_current_client(token: str = Depends(oauth2_client_scheme)):
    return get_current_user(token, scheme="client")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    verify = pwd_context.verify(plain_password, hashed_password)
    if not verify:
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    return verify


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)
