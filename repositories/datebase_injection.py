from sqlalchemy.orm import Session
from pydantic import BaseModel
from fastapi import HTTPException
from sqlalchemy.exc import InvalidRequestError, DatabaseError


def add_db(db: Session, entity: BaseModel):
    db.add(entity)
    db.commit()
    db.refresh(entity)
    return entity


def update_db(*entity: BaseModel, db: Session):
    try:
        db.commit()
        for ent in entity:
            db.refresh(ent)
        return entity[-1]
    except InvalidRequestError or DatabaseError or Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error to update: {str(e)}")


def delete_db(db: Session, entity: BaseModel):
    db.delete(entity)
    db.commit()


