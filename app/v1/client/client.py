from schemas.client import Client, ClientCreate, ClientUpdate, ClientPasswordUpdate
from typing import List
from core.database import db_dependency
from services import client as repo
from fastapi import APIRouter, HTTPException, Depends
from utils import helpers
from models import client as model
from fastapi.security import OAuth2PasswordRequestForm
from core.security import (Token, verify_password, ACCESS_TOKEN_EXPIRE_MINUTES,
                           create_access_token, TokenData, get_current_client)
from datetime import timedelta


router = APIRouter(prefix="/client")


@router.post("/login", response_model=Token, summary="Login and get an access token", tags=["Client-Login"])
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: db_dependency = db_dependency):
    client = helpers.retrieve_entity_by_email(db=db, email=form_data.username, model=model.Client)
    if not client or not verify_password(form_data.password, client.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": client.email, "client_id": client.id, "role": "client"},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer", "id": client.id}


@router.post("", response_model=Client, status_code=201, summary="Create new client", tags=["Client-Main"])
async def post_client(client: ClientCreate, db: db_dependency):
    db_client = helpers.retrieve_entity_by_email(db, email=client.email, model=model.Client)
    if db_client:
        raise HTTPException(status_code=400, detail="Email already registered")
    return repo.create_client(db=db, user=client)


@router.get("/{id}", response_model=Client, status_code=200, summary="Get the client", tags=["Client-Main"])
async def get_client(id: int, db: db_dependency, current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return helpers.retrieve_entity(db, entity_id=id, model=model.Client)


@router.get("/", response_model=List[Client], status_code=200, summary="Get all clients", tags=["Client-Main"])
async def get_clients(db: db_dependency, skip: int = 0, limit: int = 100,
                      current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return helpers.retrieve_entities(db=db, skip=skip, limit=limit, model=model.Client)


@router.put("/", response_model=Client, status_code=200, summary="Update client", tags=["Client-Main"])
async def put_client(client: ClientUpdate, db: db_dependency,
                     current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return helpers.update_entity(db=db, entity_id=current_user.client_id, entity=client, model=model.Client)


@router.put("/password", response_model=Client, status_code=200,
            summary="Update a client password", tags=["Client-Main"])
async def update_professional_password(password_update: ClientPasswordUpdate, db: db_dependency,
                                       current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return helpers.update_entity_password(db=db, entity_id=current_user.client_id,
                                          entity=password_update, model=model.Client)
