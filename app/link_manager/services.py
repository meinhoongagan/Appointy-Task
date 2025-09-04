import secrets
import string
from typing import Optional
from sqlalchemy.orm import Session
from app.link_manager import models


def generate_short_code(length: int = 8) -> str:
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


def create_link(db: Session, owner_id: int, long_url: str) -> models.Link:
    # ensure uniqueness of short_code
    short_code = generate_short_code()
    while db.query(models.Link).filter(models.Link.short_code == short_code).first() is not None:
        short_code = generate_short_code()
    link = models.Link(owner_id=owner_id, long_url=long_url, short_code=short_code)
    db.add(link)
    db.commit()
    db.refresh(link)
    return link


def get_link_by_id(db: Session, link_id: int) -> Optional[models.Link]:
    return db.query(models.Link).filter(models.Link.id == link_id).first()


def get_link_by_code(db: Session, code: str) -> Optional[models.Link]:
    return db.query(models.Link).filter(models.Link.short_code == code).first()


def list_links_for_user(db: Session, owner_id: int, skip: int = 0, limit: int = 50) -> list[models.Link]:
    return (
        db.query(models.Link)
        .filter(models.Link.owner_id == owner_id)
        .order_by(models.Link.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_link(db: Session, link: models.Link, long_url: Optional[str] = None) -> models.Link:
    if long_url is not None:
        link.long_url = long_url
    db.add(link)
    db.commit()
    db.refresh(link)
    return link


def delete_link(db: Session, link: models.Link) -> None:
    db.delete(link)
    db.commit()
