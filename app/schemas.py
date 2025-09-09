from typing import Optional
from pydantic import BaseModel
import pydantic


class TwilioPayload(BaseModel):
    body: str = pydantic.Field(..., alias="Body")
    from_: Optional[str] = pydantic.Field(None, alias="From")
    num_media: Optional[str] = pydantic.Field("0", alias="NumMedia")
    media_url: Optional[str] = pydantic.Field(None, alias="MediaUrl")

    class Config:
        populate_by_name = True
        extra = "allow"


def is_body_empty(payload: TwilioPayload) -> bool:
    return not payload.body.strip() if payload.body else True

def is_num_media_integer(payload: TwilioPayload) -> bool:
    try:
        return payload.num_media.isdigit() if payload.num_media else True
    except AttributeError:
        return False
