from schemas.client import Rating, RatingCreate
from typing import List
from core.database import db_dependency
from services import client as repo
from fastapi import APIRouter, Depends
from core.security import TokenData, get_current_client, get_current_professional
from utils import helpers
from models import client as model


router = APIRouter(prefix="/client")
professional_router = APIRouter(prefix="/professional")


@router.post("/rating", response_model=Rating, status_code=201, summary="Create a new rating",
             tags=["Client-Rating"])
async def post_rating(db: db_dependency, rating: RatingCreate, appointment_id: int, professional_id: int,
                      current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return repo.create_rating(db=db, rating=rating, appointment_id=appointment_id, client_id=current_user.client_id,
                              professional_id=professional_id)


@router.get("/rating/{id}", response_model=Rating, status_code=200, summary="Get rating", tags=["Client-Rating"])
async def get_rating(db: db_dependency, id: int, current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return helpers.retrieve_entity(db=db, entity_id=id, model=model.Rating)


@router.get("/appointment-{id}/rating", response_model=List[Rating], status_code=200,
            summary="Get rating by appointment", tags=["Client-Rating"])
async def get_rating_by_appointment(db: db_dependency, id: int, current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return helpers.retrieve_entity_by_parent(db=db, parent_id=id, model=model.Rating, parent_field="appointment_id")


@router.get("-{id}/rating", response_model=List[Rating], status_code=200,
            summary="Get rating by client", tags=["Client-Rating"])
async def get_rating_by_client(db: db_dependency, id: int, current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return helpers.retrieve_entity_by_parent(db=db, parent_id=id, model=model.Rating, parent_field="client_id")


@professional_router.get("-{id}/rating", response_model=List[Rating], status_code=200,
                         summary="Get rating by professional", tags=["professional-Rating"])
async def get_rating_by_professional(db: db_dependency, id: int,
                                     current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Professional)
    return helpers.retrieve_entity_by_parent(db=db, parent_id=id, model=model.Rating, parent_field="professional_id")
