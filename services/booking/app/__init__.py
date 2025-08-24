# ///////////////////////////////////////////////////////////////////////////
# @file: __init__.py
# @time-created: 2023/02/22
# @purpose: This file initializes the Flask application and its configuration.
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
from flask import Flask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from concurrent.futures import ThreadPoolExecutor
from decouple import config
import os
# ///////////////////////////////////////////////////////////////////////////

# create_app function
# @purpose: This function initializes the Flask app, its configuration,
#           database, migration, and thread pool.
# @returns: app, db, migrate, pool - The initialized Flask app, database,
#           migration, and thread pool.


def create_app():
    app = Flask(__name__)
    configure_app(app)
    db = SQLAlchemy(app)
    migrate = Migrate(app, db)
    pool = ThreadPoolExecutor(max_workers=10)
    return app, db, migrate, pool

# configure_app function
# @purpose: This function sets up the configuration for the Flask app.
# @param: app - The Flask app instance.

def configure_app(app):
    base = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + \
                                            os.path.join(base, 'database/booking.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'secret_key'
    # stripe configuration
    app.config['STRIPE_PUBLIC_KEY'] = config('stripe_public_key', '')
    app.config['STRIPE_SECRET_KEY'] = config('stripe_secret_key', '')

# Create the Flask app, database, migration, and thread pool
app, db, migrate, pool = create_app()

# Set up the app context, import models, and create database tables
with app.app_context():
    from app.models import *
    from app.booking_helper import create_test_data
    from app.booking_api import create_booking_slots
    db.create_all()
    create_test_data()
    create_booking_slots()

# Import and register blueprints for various APIs
from app.activity_api import activity_api
from app.booking_api import booking_api
from app.event_api import event_api
from app.facility_api import facility_api
from app.graph_api import graph_api

app.register_blueprint(activity_api)
app.register_blueprint(booking_api)
app.register_blueprint(event_api)
app.register_blueprint(facility_api)
app.register_blueprint(graph_api)
