from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db_session
from app.analytics import schemas, services

router = APIRouter()


@router.post("/record", status_code=202)
def record_click(payload: schemas.ClickIn, db: Session = Depends(get_db_session)):
    services.record_click(
        db,
        link_id=payload.link_id,
        short_code=payload.short_code,
        country=payload.country,
        user_agent=payload.user_agent,
    )
    return {"status": "accepted"}


@router.get("/stats/{short_code}", response_model=schemas.ClickStats)
def get_stats(short_code: str, db: Session = Depends(get_db_session)):
    count = services.get_click_count_by_code(db, short_code)
    return {"short_code": short_code, "total_clicks": count}
