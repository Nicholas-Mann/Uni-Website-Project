# ///////////////////////////////////////////////////////////////////////////
# @file: test_create_delete.py
# @time-created: 2023/03/19
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
# from app import app, db
from tests.fixtures.account_test_cases import (signup_normal,
                                               signup_normal_2,
                                               signup_normal_3,
                                               signup_invalid_phone,
                                               signup_invalid_email)
# ///////////////////////////////////////////////////////////////////////////


def test_create_user(client, signup_normal_2):
    res = client.post(
        "/create-user",
        json=signup_normal_2
    )
    assert res.status_code == 200
    assert res.json['message'] == 'success'


def test_verify_user_pass(client):
    res = client.post(
        "/verify-user",
        json={
            'email': 'test@test.com',
            'password': 'abc1234!'
        }
    )
    assert res.status_code == 200
    assert res.json['message'] is None


def test_verify_user_fail(client, signup_normal_2):
    res = client.post(
        "/verify-user",
        json={
            "email": signup_normal_2['email'],
            "password": signup_normal_2['password']
        }
    )
    assert res.status_code == 200
    assert res.json['message'] == "Invalid email :("


# def test_delete_user_request(client, signup_normal_3):
#     res = client.post(
#         "/create-user",
#         json=signup_normal_3
#     )
#     assert res.status_code == 200
#     res = client.post(
#         "/request-by-email",
#         json={'email': signup_normal_3['email']}
#     )
#     assert res.status_code == 200
#     user = res.json['user']
#     res = client.post(
#         "/delete-user-request",
#         json={'id': user['id']}
#     )
#     assert res.status_code == 200
#     res = client.post(
#         "/request-by-id",
#         json={'id': user['id']}
#     )
#     assert res.status_code == 200
#     assert res.json['user'] is None


# def test_create_invalid(client, 
#                         signup_invalid_phone, 
#                         signup_invalid_email):
#     res = client.post(
#         "/create-user",
#         json=signup_invalid_phone
#     )
#     assert res.status_code == 200
#     assert res.json['message'] == 'invalid phone number'

#     res = client.post(
#         "/create-user",
#         json=signup_invalid_email
#     )
#     assert res.status_code == 200
#     assert res.json['message'] == 'invalid email address'
