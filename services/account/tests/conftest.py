# ///////////////////////////////////////////////////////////////////////////
# @file: conftest.py
# @time-created: 2023/03/19
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
import pytest
from app import app, db, init_root_admin
# from tests.fixtures.account_test_cases import signup_normal
# ///////////////////////////////////////////////////////////////////////////


@pytest.fixture
def client():
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            init_root_admin()
            init_test_user(client)
            yield client
            db.drop_all()


def init_test_user(client):
    user = {
        'name': 'test_user',
        'phone': '7777777777',
        'email': 'test@test.com',
        'password': 'abc1234!',
        'isMember': False,
        'isEmployee': False
    }
    res = client.post(
        "/create-user",
        json=user
    )
