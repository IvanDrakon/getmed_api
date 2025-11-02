from typing import List
from schemas.professional import ServiceArea, ServiceAreaCreate, ServiceAreaUpdate
from core.database import db_dependency
from services import professional as repo
from core.security import TokenData, get_current_professional
from fastapi import APIRouter, Depends
from models import professional as model
from utils import helpers

router = APIRouter(prefix="/professional")


@router.post("/service-area", response_model=ServiceArea, status_code=201,
             summary="Add new service area to a professional", tags=["Professional-Service Area"])
async def post_service_area(db: db_dependency, service_area: ServiceAreaCreate,
                            current_user: TokenData = Depends(get_current_professional)):
    return repo.add_service_area(db=db, service_area=service_area, professional_id=current_user.professional_id)


@router.put("/service-area/{id}", response_model=ServiceArea, status_code=200,
            summary="Update the service area giving the id of the service area", tags=["Professional-Service Area"])
async def put_service_area(id: int, db: db_dependency, service_area: ServiceAreaUpdate,
                           current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=id, model=model.ServiceArea)
    return helpers.update_entity_fields(db=db, entity_id=id, entity=service_area, model=model.ServiceArea)


@router.get("/service-area/{id}", response_model=ServiceArea, status_code=200,
            summary="Get a service area by id", tags=["Professional-Service Area"])
async def get_service_area(id: int, db: db_dependency, current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    return helpers.retrieve_entity(db=db, entity_id=id, model=model.ServiceArea)


@router.get("-{id}/service-area", response_model=List[ServiceArea], status_code=200,
            summary="Get all service-area by professional", tags=["Professional-Service Area"])
async def get_professional_service_area(id: int, db: db_dependency,
                                        current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    return helpers.retrieve_entity_by_parent(db=db, parent_id=id, model=model.ServiceArea,
                                             parent_field="professional_id")


@router.delete("/service-area/{id}", status_code=200,
               summary="Delete a service-area", tags=["Professional-Service Area"])
async def delete_service_area(id: int, db: db_dependency, current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=id, model=model.ServiceArea)
    return helpers.remove_entity(db=db, entity_id=id, model=model.ServiceArea)
