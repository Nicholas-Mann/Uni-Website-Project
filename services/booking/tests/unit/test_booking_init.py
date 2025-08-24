# ///////////////////////////////////////////////////////////////////////////
# @file: test_app_init.py
# @time-created: 2023/03/19
# ///////////////////////////////////////////////////////////////////////////
# Import the required libraries and modules
import datetime

# Import Flask class from the flask library
from flask import Flask

# Import app, and models from the app module
from app import app
from app.models import BookingSlot
# Import test cases for booking from the tests.fixtures.booking_test_cases module
from tests.fixtures.booking_test_cases import (
    booking_test_cases_multi_1,
    booking_test_cases_multi_2,
    booking_test_cases_single_1,
    booking_test_cases_single_2,
    booking_test_cases_single_3,
    booking_test_cases_single_4,
)
# ///////////////////////////////////////////////////////////////////////////

# Define a function to test the initialization of the app
def test_app_init(client):
    # Get the app instance from the client
    app = client.application

    # Check if the app is an instance of Flask
    assert isinstance(app, Flask)

    # Check if there are 5 blueprints in the app
    assert len(app.blueprints) == 5

    # Check if there are more than 0 configurations in the app
    assert len(app.config) > 0

# Define a function to test the creation of the calendar
def test_create_calender(client):
    # Make a POST request to the /show-booking-availability endpoint with required JSON data
    res = client.post(
        "/show-booking-availability",
        json ={
            'facility_id': 1,
            'user_id': 1,
            'date': datetime.datetime.now().date().isoformat()
        }
    )

    # Check if the status code of the response is 200
    assert res.status_code == 200

    # Check if the 'table' key in the response JSON is not None
    assert res.json['table'] is not None

    # Check if the length of the 'table' key in the response JSON is 8
    assert len(res.json['table']) == 8

    # Check if each row in the 'table' key in the response JSON is not empty
    for row in res.json['table']:
        assert len(row) is not 0

    # Check if there are more than 0 booking slots in the database
    assert BookingSlot.query.count() > 0