from typing import List
from schemas.professional import Questionnaire, QuestionnaireCreate, QuestionnaireUpdate
from core.database import db_dependency
from services import professional as repo
from core.security import TokenData, get_current_professional
from fastapi import APIRouter, Depends, HTTPException
from models import professional as model
from utils import helpers


router = APIRouter(prefix="/professional")


@router.post("/questionnaire", response_model=Questionnaire, status_code=201,
             summary="Post a new questionnaire", tags=["Professional-Questionnaire"])
async def post_questionnaire(db: db_dependency, questionnaire: QuestionnaireCreate,
                             current_user: TokenData = Depends(get_current_professional)):
    return repo.add_questionnaire(db=db, questionnaire=questionnaire, professional_id=current_user.professional_id)


@router.put("/questionnaire/{id}", response_model=Questionnaire, status_code=200,
            summary="Update a questionnaire", tags=["Professional-Questionnaire"])
async def put_questionnaire(db: db_dependency, id: int, questionnaire: QuestionnaireUpdate,
                            current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=id, model=model.Questionnaire)
    return helpers.update_entity_fields(db=db, entity_id=id, entity=questionnaire, model=model.Questionnaire)


@router.get("/questionnaire/{id}", response_model=Questionnaire, status_code=200,
            summary="Get a questionnaire by id", tags=["Professional-Questionnaire"])
async def get_questionnaire(db: db_dependency, id: int, current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    return helpers.retrieve_entity(db=db, entity_id=id, model=model.Questionnaire)


@router.get("-{id}/questionnaire", response_model=List[Questionnaire], status_code=200,
            summary="Get all questionnaires of a professional", tags=["Professional-Questionnaire"])
async def get_professional_questionnaire(db: db_dependency, id: int,
                                         current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    return helpers.retrieve_entity_by_parent(db=db, parent_id=id, model=model.Questionnaire,
                                             parent_field="professional_id")


@router.delete("/questionnaire/{id}", status_code=200,
               summary="Delete the questionnaire with all questions", tags=["Professional-Questionnaire"])
async def delete_questionnaire(id: int, db: db_dependency,
                               current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=id, model=model.Questionnaire)
    try:
        questions = helpers.retrieve_entity_by_parent(db=db, parent_id=id, model=model.QuestionnaireQuestion,
                                                      parent_field="questionnaire_id")
    except HTTPException:
        return helpers.remove_entity(db=db, entity_id=id, model=model.Questionnaire)
    else:
        for question in questions:
            db.delete(question)
            db.commit()
        return helpers.remove_entity(db=db, entity_id=id, model=model.Questionnaire)
