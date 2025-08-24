# ///////////////////////////////////////////////////////////////////////////
# @file: test_cases.py
# @time-created: 2023/03/19
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
import pytest
# ///////////////////////////////////////////////////////////////////////////


@pytest.fixture
def signup_normal():
    user_dict = {
        'name': 'test_user',
        'phone': '7777777777',
        'email': 'test@test.com',
        'password': 'abc1234!',
        'isMember': False,
        'isEmployee': False
    }
    return user_dict


@pytest.fixture
def signup_normal_2():
    user_dict = {
        'name': 'test_user_2',
        'phone': '1234567890',
        'email': 'test2@test.com',
        'password': 'abc1234!',
        'isMember': False,
        'isEmployee': False
    }
    return user_dict


@pytest.fixture
def signup_normal_3():
    user_dict = {
        'name': 'test_user_3',
        'phone': '0987654321',
        'email': 'test3@test.com',
        'password': 'abc1234!',
        'isMember': False,
        'isEmployee': False
    }
    return user_dict


@pytest.fixture
def signup_invalid_phone():
    user_dict = {
        'name': 'test_user',
        'phone': '123',
        'email': 'test@test.com',
        'password': 'abc1234!',
        'isMember': False,
        'isEmployee': False
    }
    return user_dict


@pytest.fixture
def signup_invalid_email():
    user_dict = {
        'name': 'test_user',
        'phone': '7777777777',
        'email': 'test',
        'password': 'abc1234!',
        'isMember': False,
        'isEmployee': False
    }
    return user_dict
