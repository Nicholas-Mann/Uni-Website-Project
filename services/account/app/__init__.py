# ///////////////////////////////////////////////////////////////////////////
# @file: __init__.py
# @time-created: 2023/02/22
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
from flask import Flask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from concurrent.futures import ThreadPoolExecutor
import os
# ///////////////////////////////////////////////////////////////////////////


# function used to create the account module
def create_app():
    app = Flask(__name__)
    configure_app(app)
    db = SQLAlchemy(app)
    migrate = Migrate(app, db)
    pool = ThreadPoolExecutor(max_workers=10)
    return app, db, migrate, pool


# function to configure this module
def configure_app(app):
    base = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + \
                                            os.path.join(base, 'database/account.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'secret_key'


# function to hard code an admin into the database when the app is
# first started, if one does not already exist
def init_root_admin():
    admin = Admin.query.filter_by(id=1).first()
    if admin is None:
        admin = Admin("Admin",
                    "root@admin.com",
                    "abc1234!")
        admin.add_admin()
    

app, db, migrate, pool = create_app()

# create the database
with app.app_context():
    from app.models import *

    db.create_all()
    init_root_admin()

from app.account_api import account_api

app.register_blueprint(account_api)
