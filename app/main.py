from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import Base, engine
from app.core.config import settings
from app.auth.routes import router as auth_router
from app.link_manager.routes import router as link_router
from app.analytics.routes import router as analytics_router
from app.redirector.routes import router as redirect_router

app = FastAPI(title=settings.app_name, debug=settings.debug)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)

app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(link_router, prefix="/links", tags=["links"])
app.include_router(analytics_router, prefix="/analytics", tags=["analytics"])
app.include_router(redirect_router, tags=["redirect"])
