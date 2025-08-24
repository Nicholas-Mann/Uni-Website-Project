# ///////////////////////////////////////////////////////////////////////////
# @file: conftest.py
# @time-created: 2023/03/19
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
import pytest
import datetime
from app import app, db
from app.booking_helper import create_test_data
from app.booking_api import create_booking_slots
# from tests.fixtures.account_test_cases import signup_normal
# ///////////////////////////////////////////////////////////////////////////

# Define a fixture that creates a test client for the application
@pytest.fixture
def client():
    # Use the test client context manager provided by Flask
    with app.test_client() as client:
        # Use the application context provided by Flask
        with app.app_context():
            # Create the database tables
            db.create_all()

            # Add test data to the database
            create_test_data()

            # Create booking slots for testing
            create_booking_slots()

            # Yield the test client for use in the test functions
            yield client

            # Drop the database tables after the test is finished
            db.drop_all()
