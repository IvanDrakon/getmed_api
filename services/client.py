from sqlalchemy.orm import Session
from models.client import Client, Appointment, AppointmentCancellation, Rating, Notification
from models import professional as model
from schemas import client
from fastapi import HTTPException
from passlib.context import CryptContext
from core.security import get_password_hash
from utils import helpers
from repositories.datebase_injection import add_db, update_db

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_client(db: Session, user: client.ClientCreate):
    hashed_password = get_password_hash(user.password)
    db_client = Client(
        name=user.name,
        email=user.email,
        phone=user.phone,
        password_hash=hashed_password
    )
    return add_db(db=db, entity=db_client)


def create_appointment(db: Session, appointment: client.AppointmentCreate, professional_id: int, client_id: int):
    db_professional = helpers.retrieve_entity(db=db, entity_id=professional_id, model=model.Professional)
    db_client = helpers.retrieve_entity(db=db, entity_id=client_id, model=Client)
    db_appointment = Appointment(**appointment.model_dump())
    db_professional.appointment.append(db_appointment)
    db_client.appointment.append(db_appointment)
    return update_db(db_client, db_professional, db_appointment, db=db)


def create_cancellation(db: Session, cancellation: client.AppointmentCancellationCreate, appointment_id: int):
    db_appointment = helpers.retrieve_entity(db=db, entity_id=appointment_id, model=Appointment)
    if db_appointment.appointment_cancellation is not None:
        raise HTTPException(status_code=401, detail="Appointment was cancelled")
    db_cancellation = AppointmentCancellation(
        appointment=db_appointment,
        reason=cancellation.reason
    )
    return add_db(db=db, entity=db_cancellation)


def create_notification(db: Session, notification: client.NotificationCreate, appointment_id: int):
    db_appointment = helpers.retrieve_entity(db=db, entity_id=appointment_id, model=Appointment)
    db_notification = Notification(**notification.model_dump())
    db_appointment.notification.append(db_notification)
    db.commit()
    db.refresh(db_appointment)
    db.refresh(db_notification)
    return update_db(db_appointment, db_notification, db=db)


def create_rating(db: Session, rating: client.RatingCreate, professional_id: int, client_id: int,
                  appointment_id: int):
    db_professional = helpers.retrieve_entity(db=db, entity_id=professional_id, model=model.Professional)
    db_client = helpers.retrieve_entity(db=db, entity_id=client_id, model=Client)
    db_appointment = helpers.retrieve_entity(db=db, entity_id=appointment_id, model=Appointment)
    db_rating = Rating(**rating.model_dump())
    db_professional.rating.append(db_rating)
    db_client.rating.append(db_rating)
    db_appointment.rating.append(db_rating)
    return update_db(db_client, db_professional, db_appointment, db_rating, db=db)
