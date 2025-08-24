# ///////////////////////////////////////////////////////////////////////////
# @file: test_app_init.py
# @time-created: 2023/03/19
# ///////////////////////////////////////////////////////////////////////////
import datetime

# ///////////////////////////////////////////////////////////////////////////
# Import Flask class from the flask library, app, and required models
from flask import Flask
from app import app
from app.models import BookingSlot, Booking, FacilityCost, Event

# Import test cases for booking, facilities, and events
from tests.fixtures.booking_test_cases import *
from tests.fixtures.facility_test_case import *
from tests.fixtures.event_test_cases import *

# from fixtures.booking.booking_instance import booking_service as app
# ///////////////////////////////////////////////////////////////////////////


# Define a function to test the creation of booking with multiple test cases
def test_create_booking_1(client, booking_test_cases_multi_1):
    # Make a POST request to create booking with the given test case
    res = client.post("/create-booking", json=booking_test_cases_multi_1)

    # Check if the status code of the response is 200 and the response message is 'Success'
    assert res.status_code == 200
    assert res.json == {'message': 'Success'}


# Define a function to test the creation of booking with another set of multiple test cases
def test_create_booking_2(client, booking_test_cases_multi_2):
    # Make a POST request to create booking with the given test case
    res = client.post("/create-booking", json=booking_test_cases_multi_2)

    # Check if the status code of the response is 200 and the response message is 'Success'
    assert res.status_code == 200
    assert res.json == {'message': 'Success'}


# Define a function to test the creation of booking with single test cases
def test_create_booking_3(client, booking_test_cases_single_1):
    # Make a POST request to create booking with the given test case
    res = client.post("/create-booking", json=booking_test_cases_single_1)

    # Check if the status code of the response is 200 and the response message is 'Success'
    assert res.status_code == 200
    assert res.json == {'message': 'Success'}


# Define a function to test the creation of booking with another set of single test cases
def test_create_booking_4(client, booking_test_cases_single_2):
    # Make a POST request to create booking with the given test case
    res = client.post("/create-booking", json=booking_test_cases_single_2)

    # Check if the status code of the response is 200 and the response message is 'Success'
    assert res.status_code == 200
    assert res.json == {'message': 'Success'}


# Define a function to test the creation of booking with another set of single test cases
def test_create_booking_5(client, booking_test_cases_single_3):
    # Make a POST request to create booking with the given test case
    res = client.post("/create-booking", json=booking_test_cases_single_3)

    # Check if the status code of the response is 200 and the response message is 'Success'
    assert res.status_code == 200
    assert res.json == {'message': 'Success'}


# Define a function to test the creation of booking with another set of single test cases
def test_create_booking_6(client, booking_test_cases_single_4):
    # Make a POST request to create booking with the given test case
    res = client.post("/create-booking", json=booking_test_cases_single_4)

    # Check if the status code of the response is 200 and the response message is 'Success'
    assert res.status_code == 200
    assert res.json == {'message': 'Success'}


# Define a function to test the deletion of booking with multiple test cases
def test_delete_booking(client, booking_test_cases_multi_1):
    # Make a POST request to create booking with the given test case
    res = client.post("/create-booking", json=booking_test_cases_multi_1)

    # Make a POST request to remove booking with the given test case
    res = client.post("/remove-booking", json=booking_test_cases_multi_1)

    # Check if the status code of the response is 200, response message is 'Success', and the booking is removed
    assert res.status_code == 200
    assert res.json == {'message': 'Success'}
    assert Booking.query.filter_by(id_user=booking_test_cases_multi_1['user_id']).count() == 0


# Define a function to test the deletion of booking with another set of multiple test cases
def test_delete_booking_2(client, booking_test_cases_multi_2):
    # Make a POST request to create booking with the given test case
    res = client.post("/create-booking", json=booking_test_cases_multi_2)

    # Make a POST request to remove booking with the given test case
    res = client.post("/remove-booking", json=booking_test_cases_multi_2)

    # Check if the status code of the response is 200, response message is 'Success', and the booking is removed
    assert res.status_code == 200
    assert res.json == {'message': 'Success'}
    assert Booking.query.filter_by(id_user=booking_test_cases_multi_2['user_id']).count() == 0


# Define a function to test the deletion of booking with single test cases
def test_delete_booking_3(client, booking_test_cases_single_1):
    # Make a POST request to create booking with the given test case
    res = client.post("/create-booking", json=booking_test_cases_single_1)
    assert res.status_code == 200
    assert res.json == {'message': 'Success'}
    assert Booking.query.filter_by(id_user=booking_test_cases_single_1['user_id']).count() == 1

    # Make a POST request to remove booking with the given test case
    res = client.post("/remove-booking", json=booking_test_cases_single_1)

    # Check if the status code of the response is 200, response message is 'Success', and the booking is removed
    assert res.status_code == 200
    assert res.json == {'message': 'Success'}
    assert Booking.query.filter_by(id_user=booking_test_cases_single_1['user_id']).count() == 0


# Define a function to test the deletion of booking with another set of single test cases
def test_delete_booking_4(client, booking_test_cases_single_3):
    # Make a POST request to create booking with the given test case
    res = client.post("/create-booking", json=booking_test_cases_single_3)
    assert res.status_code == 200
    assert res.json == {'message': 'Success'}
    assert Booking.query.filter_by(id_user=booking_test_cases_single_3['user_id']).count() == 1

    # Make a POST request to remove booking with the given test case
    res = client.post("/remove-booking",json=booking_test_cases_single_3)

    # Check if the status code of the response is 200, response message is 'Success', and the booking is removed
    assert res.status_code == 200
    assert res.json == {'message': 'Success'}
    assert Booking.query.filter_by(id_user=booking_test_cases_single_3['user_id']).count() == 0


# Define a function to test the removal of non-existent bookings
def test_invalid_remove_booking_1(client, booking_test_cases_single_3, booking_test_cases_multi_1):
    # Make a POST request to remove a booking that doesn't exist
    res = client.post("/remove-booking", json=booking_test_cases_single_3)

    # Check if the status code of the response is 200 and the response message is an error
    assert res.status_code == 200
    assert res.json == {'message': 'Error: Booking does not exist'}
    assert Booking.query.filter_by(id_user=booking_test_cases_single_3['user_id']).count() == 0

    # Make a POST request to remove another non-existent booking
    res = client.post("/remove-booking", json=booking_test_cases_multi_1)

    # Check if the status code of the response is 200 and the response message is an error
    assert res.status_code == 200
    assert res.json == {'message': 'Error: Booking does not exist'}
    assert Booking.query.filter_by(id_user=booking_test_cases_multi_1['user_id']).count() == 0


# Define a function to test the creation of a facility with the first test case
def test_create_facility_1(client, facility_test_cases_1):
    # Make a POST request to create a facility with the given test case
    res = client.post("/create-facility", json=facility_test_cases_1)

    # Check if the status code of the response is 200, response message is 'Success', and the facility is created
    assert res.status_code == 200
    assert res.json == {'message': 'Success', 'id': 8}
    assert FacilityCost.query.count() == 8

# Define a function to test the creation of a facility with the second test case
def test_create_facility_2(client, facility_test_cases_2):
    # Make a POST request to create a facility with the given test case
    res = client.post("/create-facility", json=facility_test_cases_2)

    # Check if the status code of the response is 200, response message is 'Success', and the facility is created
    assert res.status_code == 200
    assert res.json == {'message': 'Success', 'id': 8}
    assert FacilityCost.query.count() == 8


# Define a function to test the removal of a facility with the first test case
def test_remove_facility_1(client, facility_test_cases_1):
    # Make a POST request to create a facility with the given test case
    res = client.post("/create-facility", json=facility_test_cases_1)
    assert res.status_code == 200
    assert res.json == {'message': 'Success', 'id': 8}

    # Make a POST request to remove the facility
    res = client.post("/remove-facility", json={'id': 8})

    # Check if the status code of the response is 200, response message is 'Success', and the facility is removed
    assert res.status_code == 200
    assert res.json == {'message': 'Success'}
    assert FacilityCost.query.count() == 7

# Define a function to test the removal of a facility with the second test case
def test_remove_facility_2(client, facility_test_cases_2):
    # Make a POST request to create a facility with the given test case
    res = client.post("/create-facility", json=facility_test_cases_2)
    assert res.status_code == 200
    assert res.json == {'message': 'Success', 'id': 8}

    # Make a POST request to remove the facility
    res = client.post("/remove-facility", json={'id': 8})

    # Check if the status code of the response is 200, response message is 'Success', and the facility is removed
    assert res.status_code == 200
    assert res.json == {'message': 'Success'}
    assert FacilityCost.query.count() == 7



# Define a function to test the creation of an event with the first test case
def test_create_event_1(client, event_test_cases_1):
    # Make a POST request to create an event with the given test case
    res = client.post("/create-event", json=event_test_cases_1)

    # Check if the status code of the response is 200, response message is 'Success', and the event is created
    assert res.status_code == 200
    assert res.json['message'] == 'Success'
    assert Event.query.count() == 11

# Define a function to test the creation of an event with the second test case
def test_create_event_2(client, event_test_cases_2):
    # Make a POST request to create an event with the given test case
    res = client.post("/create-event", json=event_test_cases_2)

    # Check if the status code of the response is 200, response message is 'Success', and the event is created
    assert res.status_code == 200
    assert res.json['message'] == 'Success'
    assert Event.query.count() == 11

# Define a function to test the deletion of an event with the first test case
def test_delete_event_1(client, event_test_cases_1):
    # Make a POST request to create an event with the given test case
    res = client.post("/create-event", json=event_test_cases_1)
    assert res.status_code == 200
    assert res.json['message'] == 'Success'
    assert Event.query.count() == 11

    # Make a POST request to remove the event
    res = client.post("/remove-event", json={'id': 11})

    # Check if the status code of the response is 200, response message is 'Success', and the event is removed
    assert res.status_code == 200
    assert res.json['message'] == 'Success'
    assert Event.query.count() == 10

# Define a function to test the deletion of an event with the second test case
def test_delete_event_2(client, event_test_cases_2):
    # Make a POST request to create an event with the given test case
    res = client.post("/create-event", json=event_test_cases_2)
    assert res.status_code == 200
    assert res.json['message'] == 'Success'
    assert Event.query.count() == 11

    # Make a POST request to remove the event
    res = client.post("/remove-event", json={'id': 11})

    # Check if the status code of the response is 200, response message is 'Success', and the event is removed
    assert res.status_code == 200
    assert res.json['message'] == 'Success'
    assert Event.query.count() == 10
