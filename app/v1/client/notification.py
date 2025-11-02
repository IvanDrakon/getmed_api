from typing import List
from schemas.client import Notification, NotificationCreate
from core.database import db_dependency
from services import client as repo
from fastapi import APIRouter, Depends
from core.security import TokenData, get_current_client
from utils import helpers
from models import client as model


router = APIRouter(prefix="/client")


@router.post("/appointment-{id}/notification", response_model=Notification, status_code=201,
             summary="create a new notification", tags=["Client-Notification"])
async def post_notification(db: db_dependency, id: int, notification: NotificationCreate,
                            current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return repo.create_notification(db=db, notification=notification, appointment_id=id)


@router.get("/notification/{id}", response_model=Notification, status_code=200,
            summary="Get a notification", tags=["Client-Notification"])
async def get_notification(db: db_dependency, id: int, current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return helpers.retrieve_entity(db=db, entity_id=id, model=model.Notification)


@router.get("/appointment-{id}/notification", response_model=List[Notification], status_code=200,
            summary="Get a notification", tags=["Client-Notification"])
async def get_notification_by_appointment(db: db_dependency, id: int,
                                          current_user: TokenData = Depends(get_current_client)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.client_id, model=model.Client)
    return helpers.retrieve_entity_by_parent(db=db, parent_id=id, model=model.Notification,
                                             parent_field="appointment_id")
