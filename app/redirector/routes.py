from fastapi import APIRouter, BackgroundTasks, Request, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
import httpx
from app.core.database import get_db_session
from app.link_manager.services import get_link_by_code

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
    link = get_link_by_code(db, short_code)
    if not link:
        raise HTTPException(status_code=404, detail="Short code not found")

    country = request.headers.get("X-Country")
    user_agent = request.headers.get("User-Agent")

    background.add_task(send_analytics, short_code, link.id, country, user_agent)

    return RedirectResponse(url=link.long_url, status_code=302)
