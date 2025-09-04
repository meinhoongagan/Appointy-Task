from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db_session
from app.link_manager import schemas, services
from app.auth.routes import get_current_user
from app.metrics import links_created_total
from app.auth.models import User

router = APIRouter()


@router.post("/", response_model=schemas.LinkOut)
def create_link(payload: schemas.LinkCreate, db: Session = Depends(get_db_session), current_user: User = Depends(get_current_user)):
    link = services.create_link(db, owner_id=current_user.id, long_url=str(payload.long_url))
    # metric: link created
    links_created_total.inc()
    return link


@router.get("/", response_model=List[schemas.LinkOut])
def list_links(db: Session = Depends(get_db_session), current_user: User = Depends(get_current_user)):
    return services.list_links_for_user(db, owner_id=current_user.id)


@router.get("/{link_id}", response_model=schemas.LinkOut)
def get_link(link_id: int, db: Session = Depends(get_db_session), current_user: User = Depends(get_current_user)):
    link = services.get_link_by_id(db, link_id)
    if not link or link.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Link not found")
    return link


@router.put("/{link_id}", response_model=schemas.LinkOut)
def update_link(link_id: int, payload: schemas.LinkUpdate, db: Session = Depends(get_db_session), current_user: User = Depends(get_current_user)):
    link = services.get_link_by_id(db, link_id)
    if not link or link.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Link not found")
    return services.update_link(db, link, long_url=str(payload.long_url) if payload.long_url else None)


@router.delete("/{link_id}", status_code=204)
def delete_link(link_id: int, db: Session = Depends(get_db_session), current_user: User = Depends(get_current_user)):
    link = services.get_link_by_id(db, link_id)
    if not link or link.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Link not found")
    services.delete_link(db, link)
    return None
