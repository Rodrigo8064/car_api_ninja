from ninja import NinjaAPI

from authentication.api import router as auth_router
from authentication.auth import jwt_bearer_auth

api = NinjaAPI(auth=jwt_bearer_auth)

api.add_router('/authentication/', auth_router)
api.add_router('/users/', 'users.api.router')
api.add_router('/brands/', 'cars.brand_api.router')
api.add_router('/cars/', 'cars.cars_api.router')
