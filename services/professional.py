from sqlalchemy.orm import Session
from models.professional import (Professional, Contract, ScheduleSettings, ServiceArea,
                                 PaymentSummary, Questionnaire, QuestionnaireQuestion)
from schemas import professional
from passlib.context import CryptContext
from core.security import get_password_hash
from utils import helpers
from fastapi import HTTPException
from repositories.datebase_injection import add_db, update_db

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_professional(db: Session, pro: professional.ProfessionalCreate):
    hashed_password = get_password_hash(pro.password)
    db_professional = Professional(
        name=pro.name,
        email=pro.email,
        password_hash=hashed_password,
        phone=pro.phone,
        profile_picture=pro.profile_picture,
        description=pro.description,
        is_approved=False
    )
    return add_db(db=db, entity=db_professional)


def update_professional_approved(db: Session, professional_id: int, pro: professional.ProfessionalApproveUpdate):
    return helpers.update_entity_fields(db, professional_id, pro, model=Professional)


def sign_contract(db: Session, professional_id: int):
    db_professional = helpers.retrieve_entity(db, entity_id=professional_id, model=Professional)
    db_contract = Contract()
    db_professional.contract.append(db_contract)
    update_db(db_professional, db=db)
    return db_contract


def add_service_area(db: Session, service_area: professional.ServiceAreaCreate, professional_id: int):
    db_professional = helpers.retrieve_entity(db, entity_id=professional_id, model=Professional)
    db_service_area = ServiceArea(**service_area.model_dump())
    db_professional.service_area.append(db_service_area)
    update_db(db_professional, db=db)
    return db_service_area


def add_schedule_settings(db: Session, schedule_settings: professional.ScheduleSettingsCreate, professional_id: int):
    db_professional = helpers.retrieve_entity(db, entity_id=professional_id, model=Professional)
    if db_professional.schedule_settings is not None:
        raise HTTPException(status_code=401, detail="This professional already has a schedule settings")
    db_schedule_settings = ScheduleSettings(
        professional=db_professional,
        max_appointments_per_day=schedule_settings.max_appointments_per_day,
        interval_minutes=schedule_settings.interval_minutes,
        price=schedule_settings.price
    )
    return add_db(db=db, entity=db_schedule_settings)


def add_payment_summary(db: Session, payment_summary: professional.PaymentSummaryCreate, professional_id: int):
    db_professional = helpers.retrieve_entity(db, entity_id=professional_id, model=Professional)
    db_payment_summary = PaymentSummary(**payment_summary.model_dump())
    db_professional.payment_summary.append(db_payment_summary)
    update_db(db_professional, db=db)
    return db_payment_summary


def add_questionnaire(db: Session, questionnaire: professional.QuestionnaireCreate, professional_id: int):
    db_professional = helpers.retrieve_entity(db, entity_id=professional_id, model=Professional)
    db_questionnaire = Questionnaire(**questionnaire.model_dump())
    db_professional.questionnaire.append(db_questionnaire)
    update_db(db_professional, db=db)
    return db_questionnaire


def add_question(db: Session, question: professional.QuestionnaireQuestionCreate, questionnaire_id: int,
                 professional_id: int):
    db_questionnaire = helpers.retrieve_entity(db=db, entity_id=questionnaire_id, model=Questionnaire)
    if db_questionnaire.professional_id != professional_id:
        raise HTTPException(status_code=403, detail="Not authorized to execute this action")
    db_question = QuestionnaireQuestion(**question.model_dump())
    db_questionnaire.question.append(db_question)
    update_db(db_questionnaire, db=db)
    return db_question
