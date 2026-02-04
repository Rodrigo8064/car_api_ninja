from http import HTTPStatus
from typing import List, Optional

from django.shortcuts import aget_object_or_404
from ninja import Query, Router
from ninja.errors import HttpError

from .brands_schemas import BrandPublicSchema, BrandSchema, BrandUpdateSchema
from .models import Brand, Car

router = Router(tags=['brands'])


@router.post(
    '/',
    response={HTTPStatus.CREATED: BrandPublicSchema},
    summary='Criar nova marca',
)
async def create_brand(request, brand: BrandSchema):
    if await Brand.objects.filter(name__iexact=brand.name).aexists():
        raise HttpError(HTTPStatus.BAD_REQUEST, 'Nome da marca já está em uso')

    new_brand = await Brand.objects.acreate(**brand.dict())
    return new_brand


@router.get(
    '/', response={200: List[BrandPublicSchema]}, summary='Listar marcas'
)
async def list_brands(
    request,
    offset: int = Query(0, ge=0, description='Número de registros para pular'),
    limit: int = Query(100, ge=1, le=100, description='Limite de registros'),
    search_name: Optional[str] = Query(
        None, description='Buscar por nome da marca'
    ),
    is_active: Optional[bool] = Query(
        None, description='Filtrar por marcas ativas'
    ),
):
    queryset = Brand.objects.all()

    if search_name:
        queryset = queryset.filter(name__icontains=search_name)

    if is_active is not None:
        queryset = queryset.filter(is_active=is_active)

    queryset = queryset[offset : offset + limit]

    return [brand async for brand in queryset]


@router.get(
    '/{brand_id}',
    response={HTTPStatus.OK: BrandPublicSchema},
    summary='Buscar marca por ID',
)
async def get_brand(request, brand_id: int):
    brand = await aget_object_or_404(Brand, id=brand_id)
    return brand


@router.put(
    '/{brand_id}',
    response={HTTPStatus.OK: BrandPublicSchema},
    summary='Atualizar marca',
)
async def update_brand(
    request, brand_id: int, brand_update: BrandUpdateSchema
):
    brand = await aget_object_or_404(Brand, id=brand_id)

    if brand_update.name:
        name_exists = (
            await Brand.objects
            .filter(name__iexact=brand_update.name)
            .exclude(id=brand_id)
            .aexists()
        )

        if name_exists:
            raise HttpError(
                HTTPStatus.BAD_REQUEST, 'Nome da marca já está em uso'
            )

    for attr, value in brand_update.dict().items():
        setattr(brand, attr, value)

    await brand.asave()

    return brand


@router.delete(
    '/{brand_id}',
    response={HTTPStatus.NO_CONTENT: None},
    summary='Deletar marca',
)
async def delete_brand(request, brand_id: int):
    brand = await aget_object_or_404(Brand, id=brand_id)

    has_cars = await Car.objects.filter(brand_id=brand_id).aexists()
    if has_cars:
        raise HttpError(
            HTTPStatus.BAD_REQUEST,
            'Não é possível deletar marca que possui carros associados',
        )

    await brand.adelete()
