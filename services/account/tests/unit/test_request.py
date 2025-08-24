# ///////////////////////////////////////////////////////////////////////////
# @file: test_request.py
# @time-created: 2023/03/19
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
from flask import url_for
# from app import app, db
from app.models import User, Admin
from tests.fixtures.account_test_cases import signup_normal
# ///////////////////////////////////////////////////////////////////////////


def test_request_admin_by_email(client):
    email = "root@admin.com"
    res = client.post(
        "/request-admin-by-email",
        json={"email": email}
    )
    assert res.status_code == 200
    assert res.json['admin']['email'] == email


def test_verify_admin(client):
    res = client.post(
        "/verify-admin",
        json={
            "email": "root@admin.com",
            "password": "abc1234!"
        }
    )
    assert res.status_code == 200
    assert res.json['message'] is None


def test_request_admin_by_email_invalid(client):
    email = "123@admin.com"
    res = client.post(
        "/request-admin-by-email",
        json={"email": email}
    )
    assert res.status_code == 200
    assert res.json['admin'] is None


def test_request_user_by_email(client, signup_normal):
    email = signup_normal['email']
    res = client.post(
        "/request-by-email",
        json={"email": email}
    )
    assert res.status_code == 200
    assert res.json['user']['email'] == email


def test_request_user_by_email_invalid(client):
    email = "123@test.com"
    res = client.post(
        "/request-by-email",
        json={"email": email}
    )
    assert res.status_code == 200
    assert res.json['user'] is None


def test_request_user_by_phone(client, signup_normal):
    phone = signup_normal['phone']
    res = client.post(
        "/request-by-phone",
        json={"phone": phone}
    )
    assert res.status_code == 200
    assert res.json['user']['phone'] == phone


def test_request_user_by_phone_invalid(client):
    phone = "6666666666"
    res = client.post(
        "/request-by-phone",
        json={"phone": phone}
    )
    assert res.status_code == 200
    assert res.json['user'] is None


def test_request_user_by_id(client, signup_normal):
    user_id = 1
    res = client.post(
        "/request-by-id",
        json={"id": user_id}
    )
    assert res.status_code == 200
    assert res.json['user']['id'] == user_id


def test_activate_membership(client, signup_normal):
    user_id = 1
    res = client.post(
        "/activate-membership",
        json={'id': user_id}
    )
    assert res.status_code == 200
    assert res.json['user']['isMember'] == True


def test_cancel_membership(client):
    user_id = 1
    res = client.post(
        "/cancel-membership",
        json={'id': user_id}
    )
    assert res.status_code == 200
    assert res.json['user']['isMember'] == False


def test_user_count_request(client):
    res = client.post(
        "/request-user-count"
    )
    assert res.status_code == 200


def test_request_users(client):
    res = client.post(
        "/request-users"
    )
    assert res.status_code == 200


# def test_update_user(client):
#     user_id = 1
#     res = client.post(
#         "/update-user",
#         json={
#         'id': user_id,
#         'name': 'test_updated',
#         'phone': '1212121212',
#         'email': 'test@test.com'
#         }
#     )
#     assert res.status_code == 200
#     assert res.json['user']['name'] == 'test_updated'
#     assert res.json['user']['phone'] == '1212121212'
#     assert res.json['user']['email'] == 'test@test.com'

