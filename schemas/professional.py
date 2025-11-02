from pydantic import BaseModel, EmailStr, constr
from datetime import datetime


# Professional
class ProfessionalBase(BaseModel):
    name: str
    email: EmailStr
    phone: str
    profile_picture: str | None = None
    description: str | None = None

    class Config:
        from_attributes = True


class ProfessionalCreate(ProfessionalBase):
    password: constr(min_length=8, strip_whitespace=True)


class ProfessionalUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    profile_picture: str | None = None
    description: str | None = None

    @classmethod
    def check_at_least_one_field(cls, values):
        if all(value is None for value in values.values()):
            raise ValueError("At least one field must be provided for update")
        return values

    class Config:
        from_attributes = True


class ProfessionalPasswordUpdate(BaseModel):
    current_password: str
    new_password: constr(min_length=8, strip_whitespace=True)

    class Config:
        from_attributes = True


class ProfessionalApproveUpdate(BaseModel):
    is_approved: bool

    class Config:
        from_attributes = True


class Professional(ProfessionalBase):
    id: int
    is_approved: bool = False
    created_at: datetime
    updated_at: datetime | None = None


class Login(BaseModel):
    email: EmailStr
    password: str


# Contract
class Contract(BaseModel):
    id: int
    professional_id: int
    signed_at: datetime | None = None

    class Config:
        from_attributes = True


# Service area
class ServiceAreaBase(BaseModel):
    address: str
    latitude: float
    longitude: float
    radius_km: int

    class Config:
        from_attributes = True


class ServiceAreaCreate(ServiceAreaBase):
    pass


class ServiceAreaUpdate(ServiceAreaBase):
    pass


class ServiceArea(ServiceAreaBase):
    id: int
    professional_id: int


# Schedule settings
class ScheduleSettingsBase(BaseModel):
    max_appointments_per_day: int
    interval_minutes: int
    price: float

    class Config:
        from_attributes = True


class ScheduleSettingsCreate(ScheduleSettingsBase):
    pass


class ScheduleSettingsUpdate(ScheduleSettingsBase):
    pass


class ScheduleSettings(ScheduleSettingsBase):
    id: int
    professional_id: int


# Schemas Payment summary
class PaymentSummaryBase(BaseModel):
    net_amount: float

    class Config:
        from_attributes = True


class PaymentSummaryCreate(PaymentSummaryBase):
    pass


class PaymentSummary(PaymentSummaryBase):
    id: int
    professional_id: int
    commission: float
    tax: float
    total_amount: float


# Schemas Questionnaire
class QuestionnaireBase(BaseModel):
    title: str
    description: str | None = None

    class Config:
        from_attributes = True


class QuestionnaireCreate(QuestionnaireBase):
    pass


class QuestionnaireUpdate(QuestionnaireBase):
    pass


class Questionnaire(QuestionnaireBase):
    id: int
    professional_id: int


class QuestionnaireQuestionBase(BaseModel):
    question_text: str
    requires_photo: bool = False

    class Config:
        from_attributes = True


class QuestionnaireQuestionCreate(QuestionnaireQuestionBase):
    pass


class QuestionnaireQuestionUpdate(QuestionnaireQuestionBase):
    pass


class QuestionnaireQuestion(QuestionnaireQuestionBase):
    id: int
    questionnaire_id: int
