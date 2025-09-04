from sqlalchemy.orm import Session
from sqlalchemy import func
from app.analytics import models


def record_click(
    db: Session,
    link_id: int,
    short_code: str,
    country: str | None = None,
    user_agent: str | None = None,
) -> models.ClickEvent:
    event = models.ClickEvent(link_id=link_id, short_code=short_code, country=country, user_agent=user_agent)
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def get_click_count_by_code(db: Session, short_code: str) -> int:
    return (
        db.query(func.count(models.ClickEvent.id))
        .filter(models.ClickEvent.short_code == short_code)
        .scalar()
        or 0
    )
