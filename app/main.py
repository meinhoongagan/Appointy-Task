from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import Base, engine
from app.core.config import settings
from app.auth.routes import router as auth_router
from app.link_manager.routes import router as link_router
from app.analytics.routes import router as analytics_router
from app.redirector.routes import router as redirect_router
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title=settings.app_name, debug=settings.debug)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Prometheus instrumentation before the app starts to avoid adding middleware at startup
instrumentator = Instrumentator()
instrumentator.instrument(app)
instrumentator.expose(app, endpoint="/metrics")

@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)

app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(link_router, prefix="/links", tags=["links"])
app.include_router(analytics_router, prefix="/analytics", tags=["analytics"])
app.include_router(redirect_router, tags=["redirect"])

# Simple operational endpoint to scale redirector via docker compose (for demo only)
@app.post("/ops/scale/redirector")
def scale_redirector(replicas: int = 1):
    if not settings.debug:
        raise HTTPException(status_code=403, detail="Disabled in non-debug mode")
    if replicas < 1 or replicas > 50:
        raise HTTPException(status_code=400, detail="replicas must be between 1 and 50")
    try:
        import subprocess
        result = subprocess.run(
            [
                "docker",
                "compose",
                "up",
                "-d",
                "--no-build",
                "--scale",
                f"redirector={replicas}",
                "redirector",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        return {
            "ok": result.returncode == 0,
            "code": result.returncode,
            "stdout": result.stdout[-2000:],
            "stderr": result.stderr[-2000:],
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/ops/scale/app")
def scale_app(replicas: int = 1):
    if not settings.debug:
        raise HTTPException(status_code=403, detail="Disabled in non-debug mode")
    if replicas < 1 or replicas > 50:
        raise HTTPException(status_code=400, detail="replicas must be between 1 and 50")
    try:
        import subprocess
        result = subprocess.run(
            [
                "docker",
                "compose",
                "up",
                "-d",
                "--no-build",
                "--scale",
                f"app={replicas}",
                "app",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        return {
            "ok": result.returncode == 0,
            "code": result.returncode,
            "stdout": result.stdout[-2000:],
            "stderr": result.stderr[-2000:],
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/ops/scale/auth")
def scale_auth(replicas: int = 1):
    if not settings.debug:
        raise HTTPException(status_code=403, detail="Disabled in non-debug mode")
    if replicas < 1 or replicas > 50:
        raise HTTPException(status_code=400, detail="replicas must be between 1 and 50")
    import subprocess
    result = subprocess.run([
        "docker", "compose", "up", "-d", "--no-build", "--scale", f"auth={replicas}", "auth"
    ], capture_output=True, text=True, check=False)
    return {"ok": result.returncode == 0, "code": result.returncode, "stdout": result.stdout[-2000:], "stderr": result.stderr[-2000:]}


@app.post("/ops/scale/links")
def scale_links(replicas: int = 1):
    if not settings.debug:
        raise HTTPException(status_code=403, detail="Disabled in non-debug mode")
    if replicas < 1 or replicas > 50:
        raise HTTPException(status_code=400, detail="replicas must be between 1 and 50")
    import subprocess
    result = subprocess.run([
        "docker", "compose", "up", "-d", "--no-build", "--scale", f"links={replicas}", "links"
    ], capture_output=True, text=True, check=False)
    return {"ok": result.returncode == 0, "code": result.returncode, "stdout": result.stdout[-2000:], "stderr": result.stderr[-2000:]}


@app.post("/ops/scale/analytics")
def scale_analytics(replicas: int = 1):
    if not settings.debug:
        raise HTTPException(status_code=403, detail="Disabled in non-debug mode")
    if replicas < 1 or replicas > 50:
        raise HTTPException(status_code=400, detail="replicas must be between 1 and 50")
    import subprocess
    result = subprocess.run([
        "docker", "compose", "up", "-d", "--no-build", "--scale", f"analytics={replicas}", "analytics"
    ], capture_output=True, text=True, check=False)
    return {"ok": result.returncode == 0, "code": result.returncode, "stdout": result.stdout[-2000:], "stderr": result.stderr[-2000:]}


# Unified scaling endpoint for demo autopilot behavior
@app.post("/ops/scale")
def scale(target: str, replicas: int = 1):
    if not settings.debug:
        raise HTTPException(status_code=403, detail="Disabled in non-debug mode")
    valid_targets = {
        "monolith": "app",
        "app": "app",
        "auth": "auth",
        "links": "links",
        "analytics": "analytics",
        "redirector": "redirector",
    }
    service = valid_targets.get(target.lower())
    if service is None:
        raise HTTPException(status_code=400, detail=f"invalid target. choose one of {list(valid_targets.keys())}")
    if replicas < 1 or replicas > 50:
        raise HTTPException(status_code=400, detail="replicas must be between 1 and 50")
    import subprocess
    result = subprocess.run([
        "docker", "compose", "up", "-d", "--no-build", "--scale", f"{service}={replicas}", service
    ], capture_output=True, text=True, check=False)
    return {"ok": result.returncode == 0, "code": result.returncode, "stdout": result.stdout[-2000:], "stderr": result.stderr[-2000:]}
