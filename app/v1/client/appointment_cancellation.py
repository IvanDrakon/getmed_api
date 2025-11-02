from schemas.client import AppointmentCancellation, AppointmentCancellationCreate
from core.database import db_dependency
from core.security import TokenData, get_current_client
from services import client as repo
from fastapi import APIRouter, Depends
from utils import helpers
from models import client as model


router = APIRouter(prefix="/client")


@router.post("/appointment-{id}/cancellation", response_model=AppointmentCancellation, status_code=201,
             summary="create a new cancellation", tags=["Client-Cancellation"])
async def post_cancellation(db: db_dependency, cancellation: AppointmentCancellationCreate, id: int,
                            current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return repo.create_cancellation(db=db, cancellation=cancellation, appointment_id=id)


@router.get("/cancellation/{id}", response_model=AppointmentCancellation, status_code=200,
            summary="Get the cancellation", tags=["Client-Cancellation"])
async def get_cancellation(db: db_dependency, id: int, current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return helpers.retrieve_entity(db=db, entity_id=id, model=model.AppointmentCancellation)
