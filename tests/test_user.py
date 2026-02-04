import pytest


@pytest.mark.django_db
@pytest.mark.asyncio
async def test_user_can_list_users(authenticated_client):
    client, user = authenticated_client

    response = await client.get('/api/v1/users/')

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
