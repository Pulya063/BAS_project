from fastapi import APIRouter

from app.api.routes.crm_webhooks import router as crm_router
from app.api.routes.health import router as health_router
from app.api.routes.orders import router as orders_router

api_router = APIRouter()
api_router.include_router(health_router, tags=["health"])
api_router.include_router(crm_router, prefix="/crm", tags=["crm"])
api_router.include_router(orders_router, prefix="/orders", tags=["orders"])
