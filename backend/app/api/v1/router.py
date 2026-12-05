from fastapi import APIRouter
from app.api.v1.endpoints import health, overview, events, alerts, analysis, models, sensors, knowledge, chat

api_router = APIRouter()

api_router.include_router(health.router, tags=["Health"])
api_router.include_router(overview.router, tags=["SOC Overview"])
api_router.include_router(events.router, tags=["Network Events"])
api_router.include_router(alerts.router, tags=["Alerts & Incidents"])
api_router.include_router(analysis.router, tags=["ML Flow Analysis"])
api_router.include_router(models.router, tags=["Models & Evaluation"])
api_router.include_router(sensors.router, tags=["Sensors & Ingestion"])
api_router.include_router(knowledge.router, tags=["RAG Knowledge Base"])
api_router.include_router(chat.router, tags=["AI Analyst Chat"])

