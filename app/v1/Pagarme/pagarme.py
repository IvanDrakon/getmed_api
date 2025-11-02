from fastapi import HTTPException, APIRouter
import pagarme
from schemas.pagarme import ClientData, ServiceData, CaptureRequest
from dotenv import load_dotenv
import os

load_dotenv()

PAGARME_API_KEY = os.getenv("PAGARME_API_KEY")

router = APIRouter(prefix="/pagarme")


@router.post("/reserve", tags=["Client-Pagarme"])
async def create_reservation(client_data: ClientData, service_data: ServiceData):
    try:
        transaction = pagarme.transaction.create({
            "amount": service_data.amount,
            "payment_method": "credit_card",
            "card_holder_name": client_data.card_holder_name,
            "card_cvv": client_data.card_cvv,
            "card_number": client_data.card_number,
            "card_expiration_date": client_data.card_expiration_date,
            "customer": {
                "external_id": client_data.customer_id,
                "name": client_data.name,
                "email": client_data.email,
                "type": "individual",
                "country": "br",
                "documents": [{"type": "cpf", "number": client_data.cpf}],
                "phone_numbers": [client_data.phone],
            },
            "billing": {
                "name": client_data.name,
                "address": {
                    "country": "br",
                    "state": client_data.state,
                    "city": client_data.city,
                    "neighborhood": client_data.neighborhood,
                    "street": client_data.street,
                    "street_number": client_data.street_number,
                    "zipcode": client_data.zipcode,
                },
            },
            "capture": False,
            "metadata": {
                "service_id": service_data.service_id,
            },
        })
        return {"transaction_id": transaction["id"]}
    except Exception as e:
        raise HTTPException(status_code=500,  detail=f"Error to create reservation: {str(e)}")


@router.post("/capture", tags=["Client-Pagarme"])
async def capture_transaction(capture_request: CaptureRequest):
    try:
        transaction = pagarme.transaction.capture({
            "id": capture_request.transaction_id,
            "amount": capture_request.amount,
            "split_rules":[
                {
                    "recipient_id": rule.recipient_id,
                    "amount": rule.amount,
                    "liable": rule.liable,
                    "charge_processing": rule.charge_processing_fee,
                }
                for rule in capture_request.split_rules
            ],
        })

        return {"transaction": transaction}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error to capture transaction: {str(e)}")