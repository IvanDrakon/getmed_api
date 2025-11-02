from schemas.professional import ScheduleSettings, ScheduleSettingsUpdate, ScheduleSettingsCreate
from core.database import db_dependency
from services import professional as repo
from core.security import TokenData, get_current_professional
from fastapi import APIRouter, Depends
from models import professional as model
from utils import helpers

router = APIRouter(prefix="/professional")


@router.post("/schedule", response_model=ScheduleSettings, status_code=201,
             summary="Post the schedule of a professional", tags=["Professional-Schedule Settings"])
async def post_schedule_settings(db: db_dependency, schedule_settings: ScheduleSettingsCreate,
                                 current_user: TokenData = Depends(get_current_professional)):
    return repo.add_schedule_settings(db=db, schedule_settings=schedule_settings,
                                      professional_id=current_user.professional_id)


@router.put("/schedule/update", response_model=ScheduleSettings, status_code=200,
            summary="Update the schedule of the professional", tags=["Professional-Schedule Settings"])
async def put_schedule_settings(db: db_dependency, schedule_settings: ScheduleSettingsUpdate,
                                current_user: TokenData = Depends(get_current_professional)):
    db_schedule = helpers.retrieve_entity(db=db, entity_id=current_user.professional_id, model=model.Professional)
    schedule_id = db_schedule.schedule_settings.id
    return helpers.update_entity_fields(db=db, entity_id=schedule_id, entity=schedule_settings,
                                        model=model.ScheduleSettings)


@router.get("-{id}/schedule", response_model=ScheduleSettings, status_code=200,
            summary="Get the schedule of a professional by id", tags=["Professional-Schedule Settings"])
async def get_professional_schedule_settings(id: int, db: db_dependency,
                                             current_user: TokenData = Depends(get_current_professional)):
    helpers.verify_entity(user=current_user, db=db, entity_id=current_user.professional_id, model=model.Professional)
    db_professional = helpers.retrieve_entity(db=db, entity_id=id, model=model.Professional)
    return db_professional.schedule_settings
