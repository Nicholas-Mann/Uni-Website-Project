# ///////////////////////////////////////////////////////////////////////////
# @file: test_account_init.py
# @time-created: 2023/03/19
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
from flask import Flask
# from app import app, db
from app.models import User, Admin
# from fixtures.account.account_instance import account_service as app
# ///////////////////////////////////////////////////////////////////////////


def test_app_init(client):
    app = client.application
    assert isinstance(app, Flask)
    assert len(app.blueprints) == 1
    assert len(app.config) > 0


def test_db_init(client):
    app = client.application
    with app.app_context():
        res = Admin.query.filter_by(email="root@admin.com").first()
        assert res is not None
