from pydantic import BaseModel, EmailStr, constr
from datetime import datetime


class ClientBase(BaseModel):
    name: str
    email: EmailStr
    phone: str

    class Config:
        from_attributes = True


class ClientCreate(ClientBase):
    password: constr(min_length=8, strip_whitespace=True)


class ClientUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None

    @classmethod
    def check_at_least_one_field(cls, values):
        if all(value is None for value in values.values()):
            raise ValueError("At least one field must be provided for update")
        return values

    class Config:
        from_attributes = True


class ClientPasswordUpdate(BaseModel):
    current_password: str
    new_password: constr(min_length=8, strip_whitespace=True)

    class Config:
        from_attributes = True


class Client(ClientBase):
    id: int


class AppointmentBase(BaseModel):
    schedule_at: datetime
    status: str

    class Config:
        from_attributes = True


class AppointmentCreate(AppointmentBase):
    confirmation_code: str


class AppointmentUpdate(AppointmentBase):
    pass


class Appointment(AppointmentBase):
    id: int
    professional_id: int
    client_id: int
    confirmation_code: str


class AppointmentCancellationBase(BaseModel):
    reason: str

    class Config:
        from_attributes = True


class AppointmentCancellationCreate(AppointmentCancellationBase):
    pass


class AppointmentCancellation(AppointmentCancellationBase):
    id: int
    appointment_id: int
    canceled_at: datetime


class NotificationBase(BaseModel):
    email: EmailStr

    class Config:
        from_attributes = True


class NotificationCreate(NotificationBase):
    pass


class Notification(NotificationBase):
    id: int
    appointment_id: int
    sent_at: datetime


class RatingBase(BaseModel):
    score: int
    comment: str

    class Config:
        from_attributes = True


class RatingCreate(RatingBase):
    pass


class Rating(RatingBase):
    id: int
    appointment_id: int
    client_id: int
    professional_id: int
    created_at: datetime
