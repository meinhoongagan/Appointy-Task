from pydantic import BaseModel, AnyUrl
from typing import Optional


class LinkCreate(BaseModel):
    long_url: AnyUrl


class LinkUpdate(BaseModel):
    long_url: Optional[AnyUrl] = None


class LinkOut(BaseModel):
    id: int
    long_url: str
    short_code: str

    class Config:
        from_attributes = True
