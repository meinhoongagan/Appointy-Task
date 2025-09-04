from fastapi import FastAPI
from app.link_manager.routes import router as link_router
from app.core.config import settings

app = FastAPI(title="Links Service", debug=settings.debug)

app.include_router(link_router, prefix="/links", tags=["links"]) 


