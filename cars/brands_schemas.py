from datetime import datetime
from typing import Optional

from ninja import Schema
from pydantic import ConfigDict, field_validator


class BrandSchema(Schema):
    name: str
    description: Optional[str] = None
    is_active: bool = True

    @field_validator('name')
    def name_min_length(cls, v):
        if len(v.strip()) < 2:
            raise ValueError('Nome de marca deve ter pelo menos 2 caracteres')
        return v.strip()


class BrandUpdateSchema(Schema):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

    @field_validator('name')
    def name_min_lenght(cls, v):
        if v is not None and len(v.strip()) < 2:
            raise ValueError('Nome de marca deve ter pelo menos 2 caracteres')
        return v.strip() if v is not None else v


class BrandPublicSchema(Schema):
    model_config = ConfigDict(extra='forbid', from_attributes=True)

    id: int
    name: str
    description: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime]
