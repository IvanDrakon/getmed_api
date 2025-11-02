from pydantic import BaseModel
from typing import List


class ClientData(BaseModel):
    customer_id: str
    name: str
    email: str
    cpf: str
    phone: str
    card_holder_name: str
    card_number: str
    card_expiration_date: str
    card_cvv: str
    state: str
    city: str
    neighborhood: str
    street: str
    street_number: str
    zipcode: str


class ServiceData(BaseModel):
    service_id: str
    amount: int


class SplitRule(BaseModel):
    recipient_id: str
    amount: int
    liable: bool
    charge_processing_fee: bool


class CaptureRequest(BaseModel):
    transaction_id: str
    amount: int
    split_rules: List[SplitRule]