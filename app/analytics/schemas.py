from pydantic import BaseModel
from typing import Optional


class ClickIn(BaseModel):
    short_code: str
    link_id: int
    country: Optional[str] = None
    user_agent: Optional[str] = None


class ClickStats(BaseModel):
    short_code: str
    total_clicks: int
