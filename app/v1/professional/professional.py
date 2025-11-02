from typing import List
from schemas.professional import (Professional, ProfessionalCreate, ProfessionalUpdate,
                                  ProfessionalPasswordUpdate, ProfessionalApproveUpdate)
from core.database import db_dependency
from services import professional as repo
from core.security import (Token, verify_password, ACCESS_TOKEN_EXPIRE_MINUTES,
                           create_access_token, TokenData, get_current_professional)
from fastapi import HTTPException, APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from utils import helpers
from datetime import timedelta
from models import professional as model

router = APIRouter(prefix="/professional")


@router.post("/login", response_model=Token, summary="Login and get an access token", tags=["Professional-Login"])
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: db_dependency = db_dependency):
    professional = helpers.retrieve_entity_by_email(db=db, email=form_data.username, model=model.Professional)
    if not professional or not verify_password(form_data.password, professional.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": professional.email, "professional_id": professional.id, "role": "professional"},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("", response_model=Professional, status_code=201,
             summary="Create new professional", tags=["Professional-Main"])
async def post_professional(professional: ProfessionalCreate, db: db_dependency):
    db_professional = helpers.retrieve_entity_by_email(db, email=professional.email, model=model.Professional)
    if db_professional:
        raise HTTPException(status_code=400, detail="Email already registered")
    return repo.create_professional(db=db, pro=professional)


@router.get("/{id}", response_model=Professional, status_code=200,
            summary="Get a professional by id", tags=["Professional-Main"])
async def get_professional(id: int, db: db_dependency, current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    return helpers.retrieve_entity(db, entity_id=id, model=model.Professional)


@router.get("/", response_model=List[Professional], status_code=200,
            summary="Get a list of multiples professionals ordered by id", tags=["Professional-Main"])
async def get_professionals(db: db_dependency, skip: int = 0, limit: int = 100,
                            current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    return helpers.retrieve_entities(db=db, skip=skip, limit=limit, model=model.Professional)


@router.put("/", response_model=Professional, status_code=200,
            summary="Update a professional on the database", tags=["Professional-Main"])
async def put_professional(db: db_dependency, professional: ProfessionalUpdate,
                           current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    return helpers.update_entity(db, entity_id=current_user.professional_id, entity=professional,
                                 model=model.Professional)


@router.put("/password", response_model=Professional, status_code=200,
            summary="Update a professional's password", tags=["Professional-Main"])
async def update_professional_password(password_update: ProfessionalPasswordUpdate, db: db_dependency,
                                       current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    return helpers.update_entity_password(db=db, entity_id=current_user.professional_id,
                                          entity=password_update, model=model.Professional)


@router.put("/approve/{id}", response_model=Professional, status_code=200,
            summary="Update the is_approved status from a professional", tags=["Professional-Main"])
async def put_professional_approved(id: int, db: db_dependency, professional: ProfessionalApproveUpdate):
    return repo.update_professional_approved(db, id, professional)
