from typing import List
from schemas.professional import Contract
from core.database import db_dependency
from services import professional as repo
from core.security import TokenData, get_current_professional
from fastapi import APIRouter, Depends
from utils import helpers
from models import professional as model

router = APIRouter(prefix="/professional")


@router.post("/contract", response_model=Contract, status_code=201,
             summary="Add a new signed contract to a professional", tags=["Professional-Contract"])
async def post_contract(db: db_dependency, current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    return repo.sign_contract(db=db, professional_id=current_user.professional_id)


@router.get("/contract/{id}", response_model=Contract, status_code=200,
            summary="Get a contract by id", tags=["Professional-Contract"])
async def get_contract(id: int, db: db_dependency, current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    return helpers.retrieve_entity(db=db, entity_id=id, model=model.Contract)


@router.get("-{id}/contract", response_model=List[Contract], status_code=200,
            summary="Get all contract by professional", tags=["Professional-Contract"])
async def get_professional_contract(id: int, db: db_dependency,
                                    current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    return helpers.retrieve_entity_by_parent(db=db, parent_id=id, model=model.Contract, parent_field="professional_id")
