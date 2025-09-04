from fastapi import FastAPI
from app.analytics.routes import router as analytics_router
from app.core.config import settings

app = FastAPI(title="Analytics Service", debug=settings.debug)

app.include_router(analytics_router, prefix="/analytics", tags=["analytics"]) 


