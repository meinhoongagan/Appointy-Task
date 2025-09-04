from fastapi import APIRouter, BackgroundTasks, Request, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
import httpx
from app.core.database import get_db_session
from app.link_manager.services import get_link_by_code
from app.metrics import redirects_total, redirect_processing_seconds, cache_hits_total, cache_misses_total
from app.core.cache import get_redis

router = APIRouter()


async def send_analytics(short_code: str, link_id: int, country: str | None, user_agent: str | None):
    async with httpx.AsyncClient(timeout=5.0) as client:
        try:
            await client.post(
                "http://localhost:8000/analytics/record",
                json={
                    "short_code": short_code,
                    "link_id": link_id,
                    "country": country,
                    "user_agent": user_agent,
                },
            )
        except Exception:
            # Intentionally swallow errors; redirect shouldn't be blocked
            pass


@router.get("/{short_code}")
async def redirect(short_code: str, request: Request, background: BackgroundTasks, db: Session = Depends(get_db_session)):
    # Time the redirect processing using a context manager compatible across prometheus_client versions
    with redirect_processing_seconds.time():
        # Try cache first
        redis = get_redis()
        cached_url = await redis.get(f"link:{short_code}")
        if cached_url:
            cache_hits_total.inc()
            redirects_total.labels(result="success").inc()
            return RedirectResponse(url=cached_url, status_code=302)

        # Fallback to DB and populate cache
        link = get_link_by_code(db, short_code)
        if not link:
            # metric: redirect miss
            redirects_total.labels(result="not_found").inc()
            raise HTTPException(status_code=404, detail="Short code not found")
        cache_misses_total.inc()

        country = request.headers.get("X-Country")
        user_agent = request.headers.get("User-Agent")

        background.add_task(send_analytics, short_code, link.id, country, user_agent)

        # Populate cache best-effort
        try:
            await redis.set(f"link:{short_code}", link.long_url, ex=60 * 60)
        except Exception:
            pass

        # metric: redirect success
        redirects_total.labels(result="success").inc()

        return RedirectResponse(url=link.long_url, status_code=302)