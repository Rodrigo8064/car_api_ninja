from http import HTTPStatus
from typing import List

from django.shortcuts import aget_object_or_404
from ninja import Query, Router
from ninja.errors import HttpError

from users.models import User

from .cars_schemas import (
    CarFilterSchema,
    CarPublicSchema,
    CarSchema,
    CarUpdateSchema,
)
from .models import Brand, Car

router = Router(tags=['cars'])


@router.post(
    '/',
    response={HTTPStatus.CREATED: CarPublicSchema},
    summary='Criar nova carro',
)
async def create_car(request, car: CarSchema):
    if await Car.objects.filter(plate=car.plate).aexists():
        raise HttpError(HTTPStatus.BAD_REQUEST, 'Placa já esta em uso')

    if not await Brand.objects.filter(id=car.brand_id).aexists():
        raise HttpError(HTTPStatus.NOT_FOUND, 'Marca não encontrada')

    if not await User.objects.filter(id=car.owner_id).aexists():
        raise HttpError(HTTPStatus.NOT_FOUND, 'Proprietário não encontrado')

    db_car = await Car.objects.acreate(**car.dict())

    result = await Car.objects.select_related('brand', 'owner').aget(
        id=db_car.id
    )

    return result


@router.get(
    '/', response={200: List[CarPublicSchema]}, summary='Listar carros'
)
async def list_cars(
    request,
    offset: int = Query(0, ge=0, description='Número de registros para pular'),
    limit: int = Query(100, ge=1, le=100, description='Limite de registros'),
    filters: CarFilterSchema = Query(None),
):
    queryset = Car.objects.select_related('brand', 'owner').filter(
        owner=request.auth
    )

    if filters:
        queryset = filters.filter(queryset)

    queryset = queryset[offset : offset + limit]

    return [car async for car in queryset]


@router.get(
    '/{car_id}',
    response={HTTPStatus.OK: CarPublicSchema},
    summary='Buscar carro por ID',
)
async def get_car(request, car_id: int):
    car = await aget_object_or_404(
        Car.objects.select_related('brand', 'owner'),
        id=car_id,
        owner=request.auth,
    )
    return car


@router.put(
    '/{car_id}',
    response={HTTPStatus.OK: CarPublicSchema},
    summary='Atualizar carro',
)
async def update_car(request, car_id: int, car_update: CarUpdateSchema):
    car = await aget_object_or_404(
        Car.objects.select_related('brand', 'owner'),
        id=car_id,
        owner=request.auth,
    )

    update_data = car_update.dict(exclude_unset=True)

    if 'plate' in update_data:
        plate_exists = (
            await Car.objects
            .filter(plate=update_data['plate'])
            .exclude(id=car_id)
            .aexists()
        )
        if plate_exists:
            raise HttpError(
                HTTPStatus.BAD_REQUEST,
                'Placa já está em uso por outro veículo',
            )

    if 'brand_id' in update_data:
        if not await Brand.objects.filter(
            id=update_data['brand_id']
        ).aexists():
            raise HttpError(HTTPStatus.NOT_FOUND, 'Marca não encontrada')

    update_data.pop('owner_id', None)

    for attr, value in update_data.items():
        setattr(car, attr, value)

    await car.asave()

    return car


@router.delete(
    '/{car_id}',
    response={HTTPStatus.NO_CONTENT: None},
    summary='Deletar carro',
)
async def delete_car(request, car_id: int):
    car = await aget_object_or_404(Car, id=car_id, owner=request.auth)
    await car.adelete()
