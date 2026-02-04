import pytest
from ninja.testing import TestAsyncClient

from authentication.auth import create_jwt_token
from users.models import User


@pytest.fixture
@pytest.mark.django_db
async def authenticated_client(async_db):
    user = await User.objects.acreate_user(
        username='test_driver', email='test@driver.com', password='password123'
    )

    token = create_jwt_token(user.id)

    client = TestAsyncClient(headers={'Authorization': f'Bearer {token}'})

    return client, user
