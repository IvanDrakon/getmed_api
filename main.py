from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from models.professional import Base
from app.v1.professional import (questionnaire, professional, question, payment_summary,
                                 schedules_settings, service_area, contract)
from app.v1.client import client, appointment, appointment_cancellation, notification, rating
from app.v1.Pagarme import pagarme
from core.database import engine

app = FastAPI(swagger_ui_parameters={"syntaxHighlight": {"theme": "obsidian"}})

routers = [
    professional.router,
    questionnaire.router,
    question.router,
    payment_summary.router,
    schedules_settings.router,
    service_area.router,
    contract.router,
    client.router,
    appointment.router,
    appointment.professional_router,
    appointment_cancellation.router,
    notification.router,
    rating.router,
    rating.professional_router,
    pagarme.router
]

for router in routers:
    app.include_router(router, prefix="/api")

origins = ["http://localhost:3000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

Base.metadata.create_all(bind=engine)


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title="Get Med API",
        version="0.3.0",
        description="API for Professionals and Clients",
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "ProfessionalOAuth2": {
            "type": "oauth2",
            "flows": {
                "password": {
                    "scopes": {},
                    "tokenUrl": "/api/professional/login"
                }
            }
        },
        "ClientOAuth2": {
            "type": "oauth2",
            "flows": {
                "password": {
                    "scopes": {},
                    "tokenUrl": "/api/client/login"
                }
            }
        }
    }
    for path, methods in openapi_schema["paths"].items():
        if path.startswith("/api/professional"):
            for method in methods.values():
                if path != "/api/professional/login":
                    method["security"] = [{"ProfessionalOAuth2": []}]
        elif path.startswith("/api/client"):
            for method in methods.values():
                if path not in ["/api/client/login", "/api/client"]:
                    method["security"] = [{"ClientOAuth2": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


if __name__ == '__main__':
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
