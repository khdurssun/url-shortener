from datetime import datetime

from pydantic import BaseModel, ConfigDict, HttpUrl


class LinkCreateRequest(BaseModel):
    original_url: HttpUrl


class LinkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    short_code: str
    short_url: str
    original_url: str
    clicks: int
    created_at: datetime