from typing import List
from schemas.professional import QuestionnaireQuestion, QuestionnaireQuestionCreate, QuestionnaireQuestionUpdate
from core.database import db_dependency
from services import professional as repo
from core.security import TokenData, get_current_professional
from fastapi import APIRouter, Depends
from utils import helpers
from models import professional as model

router = APIRouter(prefix="/professional")


@router.post("/questionnaire-{id}/question", response_model=QuestionnaireQuestion, status_code=201,
             summary="Post a new question into a questionnaire", tags=["Professional-Question"])
async def post_question(db: db_dependency, question: QuestionnaireQuestionCreate, id: int,
                        current_user: TokenData = Depends(get_current_professional)):
    return repo.add_question(db=db, question=question, questionnaire_id=id,
                             professional_id=current_user.professional_id)


@router.put("/questionnaire/question/{id}", response_model=QuestionnaireQuestion, status_code=200,
            summary="Update a question from a questionnaire", tags=["Professional-Question"])
async def put_question(db: db_dependency, question: QuestionnaireQuestionUpdate, id: int,
                       current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(db=db, user=current_user, entity_id=id, model=model.QuestionnaireQuestion)
    return helpers.update_entity_fields(db=db, entity_id=id, entity=question, model=model.QuestionnaireQuestion)


@router.get("/questionnaire/question/{id}", response_model=QuestionnaireQuestion, status_code=200,
            summary="Get a question by id", tags=["Professional-Question"])
async def get_question(db: db_dependency, id: int, current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    return helpers.retrieve_entity(db=db, entity_id=id, model=model.QuestionnaireQuestion)


@router.get("/questionnaire-{id}/question", response_model=List[QuestionnaireQuestion],
            status_code=200, summary="get all question from a questionnaire", tags=["Professional-Question"])
async def get_questionnaire_question(db: db_dependency, id: int,
                                     current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    return helpers.retrieve_entity_by_parent(db=db, parent_id=id, model=model.QuestionnaireQuestion,
                                             parent_field="questionnaire_id")


@router.delete("/questionnaire/question/{id}", status_code=200,
               summary="Delete a question from the questionnaire", tags=["Professional-Question"])
async def delete_question(id: int, db: db_dependency,
                          current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(db=db, user=current_user, entity_id=id, model=model.QuestionnaireQuestion)
    return helpers.remove_entity(db=db, entity_id=id, model=model.QuestionnaireQuestion)
