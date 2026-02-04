from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Annotated, Optional

from ninja import FilterLookup, FilterSchema, Schema
from pydantic import ConfigDict, field_validator

from users.schemas import UserPublicSchema

from .brands_schemas import BrandPublicSchema


class FuelType(str, Enum):
    GASOLINE = 'gasoline'
    ETHANOL = 'ethanol'
    FLEX = 'flex'
    DIESEL = 'diesel'
    ELECTRIC = 'electric'
    HYBRID = 'hybrid'


class TransmissionType(str, Enum):
    MANUAL = 'manual'
    AUTOMATIC = 'automatic'
    SEMI_AUTOMATIC = 'semi_automatic'
    CVT = 'cvt'


class CarSchema(Schema):
    model: str
    factory_year: int
    model_year: int
    color: str
    plate: str
    fuel_type: FuelType
    transmission: TransmissionType
    price: Decimal
    description: Optional[str] = None
    is_available: bool = True
    brand_id: int
    owner_id: int

    @field_validator('model')
    def model_min_length(cls, v):
        if len(v.strip()) < 2:
            raise ValueError('Modelo deve ter pelo menos 2 caracteres')
        return v.strip()

    @field_validator('color')
    def color_min_length(cls, v):
        if len(v.strip()) < 2:
            raise ValueError('Cor deve ter pelo menos 2 caracteres')
        return v.strip()

    @field_validator('plate')
    def plate_format(cls, v):
        plate = v.strip().upper()
        if len(plate) < 7 or len(plate) > 10:
            raise ValueError('Placa deve ter entre 7 e 10 caracteres')
        return plate

    @field_validator('factory_year', 'model_year')
    def year_validation(cls, v):
        if v < 1900 or v > 2030:
            raise ValueError('Ano deve estar entre 1900 e 2030')
        return v

    @field_validator('price')
    def price_validation(cls, v):
        if v <= 0:
            raise ValueError('Preço deve ser maior que zero')
        return v


class CarUpdateSchema(Schema):
    model: Optional[str] = None
    factory_year: Optional[int] = None
    model_year: Optional[int] = None
    color: Optional[str] = None
    plate: Optional[str] = None
    fuel_type: Optional[FuelType] = None
    transmission: Optional[TransmissionType] = None
    price: Optional[Decimal] = None
    description: Optional[str] = None
    is_available: Optional[bool] = None
    brand_id: Optional[int] = None
    owner_id: Optional[int] = None

    @field_validator('model')
    def model_min_length(cls, v):
        if v is not None and len(v.strip()) < 2:
            raise ValueError('Modelo deve ter pelo menos 2 caracteres')
        return v.strip() if v is not None else v

    @field_validator('color')
    def color_min_length(cls, v):
        if v is not None and len(v.strip()) < 2:
            raise ValueError('Cor deve ter pelo menos 2 caracteres')
        return v.strip() if v is not None else v

    @field_validator('plate')
    def plate_format(cls, v):
        if v is not None:
            plate = v.strip().upper()
            if len(plate) < 7 or len(plate) > 10:
                raise ValueError('Placa deve ter entre 7 e 10 caracteres')
            return plate
        return v

    @field_validator('factory_year', 'model_year')
    def year_validation(cls, v):
        if v is not None and (v < 1900 or v > 2030):
            raise ValueError('Ano deve estar entre 1900 e 2030')
        return v

    @field_validator('price')
    def price_validation(cls, v):
        if v is not None and v <= 0:
            raise ValueError('Preço deve ser maior que zero')
        return v


class CarPublicSchema(Schema):
    model_config = ConfigDict(from_attributes=True)

    id: int
    model: str
    factory_year: int
    model_year: int
    color: str
    plate: str
    fuel_type: FuelType
    transmission: TransmissionType
    price: Decimal
    description: Optional[str]
    is_available: bool
    brand_id: int
    owner_id: int
    created_at: datetime
    updated_at: Optional[datetime]
    brand: BrandPublicSchema
    owner: UserPublicSchema


class CarFilterSchema(FilterSchema):
    search: Annotated[
        Optional[str],
        FilterLookup([
            'model__icontains',
            'color__icontains',
            'plate__icontains',
        ]),
    ] = None
    brand_id: Optional[int] = None
    is_available: Optional[bool] = None
    transmission: Optional[TransmissionType] = None
    fuel_type: Optional[FuelType] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
