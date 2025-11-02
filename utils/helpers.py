from typing import Type, TypeVar, List
from sqlalchemy.orm import Session
from fastapi import HTTPException
from pydantic import EmailStr
from pydantic import BaseModel
from core.security import get_password_hash, verify_password, TokenData
from repositories.datebase_injection import update_db, delete_db

T = TypeVar("T")


def retrieve_entity(db: Session, entity_id: int, model: Type[T]) -> T:
    db_entity = db.query(model).get(entity_id)
    if db_entity is None:
        raise HTTPException(status_code=404, detail=f"{model.__name__} not found")
    return db_entity


def retrieve_entity_by_email(db: Session, email: EmailStr, model: Type[T]) -> T:
    if not hasattr(model, "email"):
        raise ValueError(f"The model {model.__name__} does not have a attribute named 'email'")
    db_entity = db.query(model).filter(model.email == email).first()
    return db_entity


def retrieve_entities(db: Session, model: Type[T], skip: int = 0, limit: int = 100) -> T:
    db_entity = db.query(model).offset(skip).limit(limit).all()
    if db_entity is None:
        raise HTTPException(status_code=404, detail=f"No {model.__name__} registered or wrong query params")
    return db_entity


def verify_entity(user: TokenData, db: Session, entity_id: int, model: Type[T]) -> T:
    db_entity = retrieve_entity(db, entity_id=entity_id, model=model)
    error = HTTPException(status_code=403, detail="Not authorized to execute this action")
    if hasattr(db_entity, "email"):
        if user.email != db_entity.email:
            raise error
    elif hasattr(db_entity, "professional_id"):
        if user.professional_id != db_entity.professional_id:
            raise error
    return db_entity


def update_entity_fields(db: Session, entity_id: int, entity: BaseModel, model: Type[T]) -> T:
    db_entity = retrieve_entity(db=db, entity_id=entity_id, model=model)
    for key, value in entity.model_dump(exclude_unset=True).items():
        setattr(db_entity, key, value)
    return update_db(db_entity, db=db)


def update_entity(db: Session, entity_id: int, entity: BaseModel, model: Type[T]) -> T:
    db_entity = retrieve_entity(db=db, entity_id=entity_id, model=model)
    if entity.email and entity.email != db_entity.email:
        check_email = retrieve_entity_by_email(db=db, email=entity.email, model=model)
        if check_email and check_email.id != entity_id:
            raise HTTPException(status_code=400, detail="Email already registered")
    update_data = entity.model_dump(exclude_unset=True)
    if update_data:
        return update_entity_fields(db=db, entity_id=entity_id, entity=entity, model=model)
    return db_entity


def update_entity_password(db: Session, entity_id: int, entity: BaseModel, model: Type[T]) -> T:
    db_entity = retrieve_entity(db=db, entity_id=entity_id, model=model)
    verify_password(entity.current_password, db_entity.password_hash)
    db_entity.password_hash = get_password_hash(entity.new_password)
    return update_db(db_entity, db=db)


def retrieve_entity_by_parent(db: Session, parent_id: int, model: Type[T], parent_field: str) -> List[T]:
    db_entity = db.query(model).filter(getattr(model, parent_field) == parent_id).all()
    if not db_entity:
        raise HTTPException(status_code=404, detail=f"{model.__name__} not found")
    return db_entity


def remove_entity(db: Session, entity_id: int, model: Type[T]) -> T:
    db_entity = retrieve_entity(db=db, entity_id=entity_id, model=model)
    delete_db(db=db, entity=db_entity)
    return {"message": f"{model.__name__} has been removed"}
