from fastapi import FastAPI
from app.auth.routes import router as auth_router
from app.core.config import settings

app = FastAPI(title="Auth Service", debug=settings.debug)

app.include_router(auth_router, prefix="/auth", tags=["auth"]) 


