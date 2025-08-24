# ///////////////////////////////////////////////////////////////////////////
# @file: facility_api.py
# @time-created: 2023/02/25
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
# from booking import app
from flask import Blueprint, request
from app import db
from app.models import Facility, Event, FacilityCost
import re
import datetime

# ///////////////////////////////////////////////////////////////////////////

#Route for creating a new facility
facility_api = Blueprint('facility_api', __name__)


@facility_api.route('/create-facility', methods=['GET', 'POST'])
def create_facility():
    # Get the data from the request
    data = request.get_json()

    # Validation checks for the input data
    # Check if the facility name is valid
    if re.search(r'[a-zA-Z0-9]', data['name']) is None:  
        return {"message": "Error: Facility name is invalid"}
    # Check if the capacity is valid
    if int(data['capacity']) < 0:  
        return {"message": "Error: Capacity is invalid"}
    # Check if the opening time is provided
    if "opening_time" not in data:  
        return {"message": "Error: No opening time provided"}
    # Check if the closing time is provided
    if "closing_time" not in data:  
        return {"message": "Error: No closing time provided"}
    # Check if the session duration is valid
    if int(data['session_duration']) < 0:  
        return {"message": "Error: session duration is invalid"}
    # Check if the slot duration is valid
    if int(data['slot_duration']) < 0:  
        return {"message": "Error: slot duration is invalid"}
    # Check if the general use is provided
    if "general_use" not in data:  
        return {"message": "Error: No general use provided"}


    # Converting opening and closing times from string to datetime.time objects
    opening = datetime.time(int(data['opening_time'][0:2]),int(data['opening_time'][3:5]),int(data['opening_time'][6:8]))
    closing = datetime.time(int(data['closing_time'][0:2]),int(data['closing_time'][3:5]),int(data['closing_time'][6:8]))


    # Creating a new Facility object using the validated data
    facility = Facility(data['name'], data['capacity'], opening, closing, 
                        data['session_duration'], data['slot_duration'], data['general_use'])
    
    # Adding the new Facility object to the session
    db.session.add(facility)
    db.session.commit()

    # Creating a new FacilityCost object with the default cost of 0 for the newly created facility
    new_facility = Facility.query.filter_by(name=data['name']).first()
    print(new_facility.id, flush=True)
    cost = FacilityCost(0, new_facility.id, 'price_1MrNWZC1NwP1lP0CSPe0112a', 'prod_NcMTov64ouTLK1')

    # Adding the new FacilityCost object to the session
    db.session.add(cost)
    db.session.commit()
    
    return {"message": "Success", "id": facility.id}


@facility_api.route('/remove-facility', methods=['GET', 'POST'])
def remove_facility():
    # get the data from the request
    data = request.get_json()
    # removing facility by id
    if "id" in data:
        # checking if the facility exists
        if Facility.query.filter_by(id=data['id']).first() is None:
            return {"message": "Error: Facility does not exist"}
        # removing the facility
        Facility.query.filter_by(id=data['id']).delete()
        FacilityCost.query.filter_by(facility_id=data['id']).delete()
        Event.query.filter_by(facility_id=data['id']).delete()
        db.session.commit()
        return {"message": "Success"}
    # removing facility by name
    elif "name" in data:
        # checking if the facility exists
        if Facility.query.filter_by(name=data['name']).first() is None:
            return {"message": "Error: Facility does not exist"}
        # removing the facility
        Facility.query.filter_by(name=data['name']).delete()
        FacilityCost.query.filter_by(facility_id=data['id']).delete()
        Event.query.filter_by(facility_id=data['id']).delete()
        db.session.commit()
        return {"message": "Success"}
    return {"message": "Error: Invalid request"}


@facility_api.route('/request-facility', methods=['GET', 'POST'])
def request_facility():
    # Get the data from the request
    data = request.get_json()
    # Request facility by id
    if "id" in data:
        # Checking if the facility exists
        facility = Facility.query.filter_by(id=data['id']).first()
        if facility is None:
            return {"message": "Error: Facility does not exist"}
        # Create a dictionary with facility details
        facility_dict = {
            "id": facility.id,
            "name": facility.name,
            "capacity": facility.capacity,
            "opening_time": facility.opening_time.isoformat(),
            "closing_time": facility.closing_time.isoformat(),
            "session_duration": facility.session_duration,
            "slot_duration": facility.slot_duration,
            "general_use": facility.general_use
        }
        return {"facility": facility_dict}
    # Request facility by name
    elif "name" in data:
        # Checking if the facility exists
        facility = Facility.query.filter_by(name=data['name']).first()
        if facility is None:
            return {"message": "Error: Facility does not exist"}
        # Create a dictionary with facility details
        facility_dict = {
            "id": facility.id,
            "name": facility.name,
            "capacity": facility.capacity,
            "opening_time": facility.opening_time.isoformat(),
            "closing_time": facility.closing_time.isoformat(),
            "session_duration": facility.session_duration,
            "slot_duration": facility.slot_duration,
            "general_use": facility.general_use
        }
        return {"facility": facility_dict}
    return {"message": "Error: Invalid request"}


@facility_api.route('/request-facilities', methods=['GET', 'POST'])
def request_facilities():
    # Retrieve all facilities
    facilities = Facility.query.all()
    if facilities is None:
        return {"message": "Error: No facilities exist"}
    facilities_list = []
    for facility in facilities:
        # Retrieve all events for the current facility, sorted by day and start time
        events = Event.query.filter_by(facility_id=facility.id).order_by(Event.day).order_by(Event.start_time).all()
        for event in events:
            # Create a dictionary for each event containing its details
            event_dict = {
                "id": event.id,
                "name": event.name,
                "day": event.day,
                "start_time": event.start_time.isoformat(),
                "end_time": event.end_time.isoformat(),
                "bookable": event.bookable,
            }
            events[events.index(event)] = event_dict
        # Create a dictionary for the current facility containing its details and events
        facility_dict = {
            "id": facility.id,
            "name": facility.name,
            "capacity": facility.capacity,
            "opening_time": facility.opening_time.isoformat(),
            "closing_time": facility.closing_time.isoformat(),
            "session_duration": facility.session_duration, 
            "slot_duration": facility.slot_duration,
            "general_use": facility.general_use,
            "events": events
        }
        # Add the facility dictionary to the list of facilities
        facilities_list.append(facility_dict)
    # Return the list of facilities with their events
    return {"facilities": facilities_list}
