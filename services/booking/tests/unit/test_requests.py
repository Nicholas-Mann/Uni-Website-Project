# ///////////////////////////////////////////////////////////////////////////
# @file: test_app_init.py
# @time-created: 2023/03/19
# ///////////////////////////////////////////////////////////////////////////
import datetime

# ///////////////////////////////////////////////////////////////////////////
# imports
from flask import Flask
from app import app
from app.models import BookingSlot, Booking
from tests.fixtures.booking_test_cases import booking_test_cases_multi_1, \
    booking_test_cases_multi_2, \
    booking_test_cases_single_1, \
    booking_test_cases_single_2, \
    booking_test_cases_single_3, \
    booking_test_cases_single_4

# from fixtures.booking.booking_instance import booking_service as app
# ///////////////////////////////////////////////////////////////////////////

def test_request_booking_1(client, booking_test_cases_multi_1):
    # Send a POST request to create a booking
    res = client.post( "/create-booking",json=booking_test_cases_multi_1)
    # Check if the status code is 200 (success)
    assert res.status_code == 200  
    # Check if the response message is "Success"
    assert res.json == {'message': 'Success'}  

    # Send a POST request to request bookings for a user
    res = client.post( "/request-bookings",json={'user_id': booking_test_cases_multi_1['user_id']})
    # Check if the status code is 200 (success)
    assert res.status_code == 200  
    # Check if bookings are returned in the response
    assert res.json != {"message": "Error: Booking does not exist"} 
    # Check if bookings are returned in the response
    assert res.json['bookings'] is not None  
    # Check if the number of bookings is 3
    assert len(res.json['bookings']) == 3  

def test_request_booking_2(client, booking_test_cases_single_3):
     # Send a POST request to create a booking
    res = client.post( "/create-booking",json=booking_test_cases_single_3)
    # Check if the status code is 200 (success)
    assert res.status_code == 200  
    # Check if the response message is "Success"
    assert res.json == {'message': 'Success'}  

    # Send a POST request to request bookings for a user
    res = client.post("/request-bookings",json={'user_id': booking_test_cases_single_3['user_id']})
    # Check if the status code is 200 (success)
    assert res.status_code == 200  
    # Check if the number of bookings is 1
    assert len(res.json['bookings']) == 1  

def test_request_facility_price(client):
    # Send a GET request to request facility pricing
    res = client.get('request-facility-pricing')  

    # Check if 7 facility costs are returned
    assert len(res.json['cost']) == 7 

def test_request_misc_prices(client):
    res = client.get('request-misc-pricing')  # Send a GET request to request miscellaneous pricing

    # Check if the monthly membership price is returned
    assert res.json['monthly_membership'] is not None  
    # Check if the monthly membership price is not 0
    assert res.json['monthly_membership'] is not 0  
    # Check if the annual membership price is returned   
    assert res.json['annual_membership'] is not None   
    # Check if the annual membership price is not 0
    assert res.json['annual_membership'] is not 0      
    # Check if the discount is returned
    assert res.json['discount'] is not None            
    # Check if the discount is not 0
    assert res.json['discount'] is not 0               

def test_request_facility_1(client):
    # Send a POST request to request a facility by ID
    res = client.post("/request-facility",json={'id': 1,})
    # Check if the status code is 200 (success)
    assert res.status_code == 200  
    # Check if there's no error message
    assert res.json != {"message": "Error: Facility does not exist"}  
    # Check if a facility is returned in the response
    assert res.json['facility'] is not None  



def test_request_facility_2(client):
    # Send a POST request to request a facility by name
    res = client.post( "/request-facility",json={'name': 'Climbing Wall',})
    # Check if the status code is 200 (success)
    assert res.status_code == 200  
    # Check if there's no error message
    assert res.json != {"message": "Error: Facility does not exist"}  
    # Check if a facility is returned in the response
    assert res.json['facility'] is not None  

def test_request_facility_3(client):
    # Send a GET request to request all facilities
    res = client.get("/request-facilities")
    # Check if the status code is 200 (success)
    assert res.status_code == 200  
     # Check if there's no error message
    assert res.json != {"message": "Error: No facilities exist"} 
    # Check if facilities are returned in the response
    assert res.json['facilities'] is not None
    # Check if the number of facilities is 7  
    assert len(res.json['facilities']) == 7  

def test_request_event_1(client):
    # Send a POST request to request an event by ID
    res = client.post("/request-event",json={'id': 1,})
    # Check if the status code is 200 (success)
    assert res.status_code == 200  
    # Check if there's no error message
    assert res.json != {"message": "Error: Event does not exist"}  
    assert res.json != {"message": "Error: No event id provided"} 
    # Check if the response message is "Success"
    assert res.json['message'] == 'Success'  

def test_request_event_2(client):
    # Send a POST request to request an event by ID
    res = client.post("/request-event",json={'id': '7',})
    # Check if the status code is 200 (success)
    assert res.status_code == 200  
    # Check if there's no error message
    assert res.json != {"message": "Error: Event does not exist"}  
    assert res.json != {"message": "Error: No event name provided"}  
    # Check if the response message is "Success"
    assert res.json['message'] == 'Success'  

def test_request_event_3(client):
    # Send a GET request to request all events
    res = client.get(  "/request-events",)
    # Check if the status code is 200 (success)
    assert res.status_code == 200  
    # Check if there's no error message
    assert res.json != {"message": "Error: No events exist"}
    # Check if events are returned in the response
    assert res.json['events'] is not None  
    # Check if there is at least one event in the response
    assert len(res.json['events']) > 0  
