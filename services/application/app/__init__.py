# ///////////////////////////////////////////////////////////////////////////
# @file: __init__.py
# @time-created: 2023/02/20
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
from flask import Flask
from concurrent.futures import ThreadPoolExecutor
from decouple import config
import os
# ///////////////////////////////////////////////////////////////////////////


def create_app():
    """
    Create an application instance and its 
    related resources and return them.
    """
    # create the application instance
    app = Flask(__name__)
    # configure the application instance
    configure_app(app)
    # create a thread pool
    pool = ThreadPoolExecutor(max_workers=10)
    return app, pool


def configure_app(app):
    """Configure the application instance."""

    # app cache config
    app.config['SEND_FILE_MAX_AGE_DEFAULT'] = -1 # debug(disable cache)
    # app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 43200 #deploy(12 hours cache)

    # mail configuration
    # app.config['MAIL_SERVER'] = config('email_server', '')
    # app.config['MAIL_PORT'] = config('email_port', '')
    # app.config['MAIL_USE_SSL'] = True
    # app.config['MAIL_USERNAME'] = config('email_username', '')
    # app.config['MAIL_PASSWORD'] = config('email_password', '')

    # secret key configuration
    app.config['SECRET_KEY'] = config('secret_key', '')
    app.config['SECURITY_PASSWORD_SALT'] = config('security_password_salt', '')

    # database configuration
    # app.config['SQLALCHEMY_DATABASE_URI'] = config('database_uri', '')
    # app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    # app.config['SQLALCHEMY_BINDS'] = {
    #     'account_service': config('account_service', ''),
    #     'booking_service': config('booking_service', '')
    # }

    # save uploaded files configuration
    app.config['UPLOAD_FOLDER'] = os.path.join('.', os.path.dirname(__file__),
                                               config('upload_folder', ''))

    # sijax configuration
    # path = os.path.join('.', os.path.dirname(__file__), 'static/js/sijax/')
    # app.config['SIJAX_STATIC_PATH'] = path
    # app.config['SIJAX_JSON_URI'] = '/static/js/sijax/json2.js'
    # flask_sijax.Sijax(app)

    # stripe configuration
    app.config['STRIPE_PUBLIC_KEY'] = config('stripe_public_key', '')
    app.config['STRIPE_SECRET_KEY'] = config('stripe_secret_key', '')

    # debug configuration
    app.config['DEBUG'] = True


app, pool = create_app()

# import all the apis here
from app.app_views import app_views
from app.payment_views import payment_views
from app.admin_views import admin_views
app.register_blueprint(app_views)
app.register_blueprint(payment_views)
app.register_blueprint(admin_views)
