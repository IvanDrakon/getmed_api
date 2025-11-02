from typing import List
from schemas.professional import PaymentSummary, PaymentSummaryCreate
from core.database import db_dependency
from services import professional as repo
from core.security import TokenData, get_current_professional
from fastapi import APIRouter, Depends
from models import professional as model
from utils import helpers

router = APIRouter(prefix="/professional")


@router.post("/payment-summary", response_model=PaymentSummary, status_code=201,
             summary="Post a new payment summary in the system ", tags=["Professional-Payment Summary"])
async def post_payment_summary(db: db_dependency, payment_summary: PaymentSummaryCreate,
                               current_user: TokenData = Depends(get_current_professional)):
    return repo.add_payment_summary(db=db, payment_summary=payment_summary,
                                    professional_id=current_user.professional_id)


@router.get("/payment-summary/{id}", response_model=PaymentSummary, status_code=200,
            summary="Get a payment summary by id", tags=["Professional-Payment Summary"])
async def get_payment_summary(db: db_dependency, id: int, current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    return helpers.retrieve_entity(db=db, entity_id=id, model=model.PaymentSummary)


@router.get("-{id}/payment-summary", response_model=List[PaymentSummary], status_code=200,
            summary="Get all payments of a professional", tags=["Professional-Payment Summary"])
async def get_professional_payment_summary(db: db_dependency, id: int,
                                           current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    return helpers.retrieve_entity_by_parent(db=db, parent_id=id, model=model.PaymentSummary,
                                             parent_field="professional_id")
