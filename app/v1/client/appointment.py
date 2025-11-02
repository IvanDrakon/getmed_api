from schemas.client import Appointment, AppointmentCreate, AppointmentUpdate
from typing import List
from core.database import db_dependency
from services import client as repo
from fastapi import APIRouter, Depends
from core.security import TokenData, get_current_client, get_current_professional
from utils import helpers
from models import client as model


router = APIRouter(prefix="/client")
professional_router = APIRouter(prefix="/professional")


@router.post("/appointment", response_model=Appointment, summary="Create a appointment",
             tags=["Client-Appointment"], status_code=201)
async def post_appointment(db: db_dependency, appointment: AppointmentCreate, professional_id: int,
                           current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return repo.create_appointment(db=db, appointment=appointment, professional_id=professional_id,
                                   client_id=current_user.client_id)


@router.get("/appointment/{id}", response_model=Appointment, summary="Get appointment",
            tags=["Client-Appointment"], status_code=200)
async def get_appointment(id: int, db: db_dependency, current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return helpers.retrieve_entity(db=db, entity_id=id, model=model.Appointment)


@router.get("-{id}/appointment", response_model=List[Appointment], summary="Get all appointments from a client",
            tags=["Client-Appointment"], status_code=200)
async def get_appointment_by_client(db: db_dependency, id: int,current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return helpers.retrieve_entity_by_parent(db=db, parent_id=id, model=model.Appointment, parent_field="client_id")


@professional_router.get("-{id}/appointment", response_model=List[Appointment],  status_code=200,
                         summary="Get all appointments from a professional", tags=["professional-Appointment"])
async def get_appointment_by_professional(db: db_dependency, id: int,
                                          current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    return helpers.retrieve_entity_by_parent(db=db, parent_id=id,
                                             model=model.Appointment, parent_field="professional_id")


@router.put("/appointment/{id}", response_model=Appointment, status_code=200, summary="Update a appointment",
            tags=["Client-Appointment"])
async def put_appointment(db: db_dependency, id: int, appointment: AppointmentUpdate,
                          current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return helpers.update_entity_fields(db=db, entity_id=id, entity=appointment, model=model.Appointment)
