# ///////////////////////////////////////////////////////////////////////////
# @file: event_api.py
# @time-created: 2023/02/25
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
# from booking import app
from flask import Blueprint, request
from app import db
from app.models import Event, Activity, Facility
import datetime
import re

# ///////////////////////////////////////////////////////////////////////////

# Creating the event API blueprint
event_api = Blueprint('event_api', __name__)

# Route to create a new event
@event_api.route('/create-event', methods=['GET', 'POST'])
def create_event():
    # get the data from the request
    data = request.get_json()

    # Checking for data validity
    if re.search(r'[a-zA-Z0-9]', data['name']) is None:
        return {"message": "Error: name is invalid"}
    if "start_time" not in data:
        return {"message": "Error: No start time provided"}
    if "end_time" not in data:
        return {"message": "Error: No end time provided"}
    if re.search(r'[a-zA-Z]', data['day']) is None:
        return {"message": "Error: day name is invalid"}
    if "bookable" not in data:
        return {"message": "Error: No bookable provided"}
    
    # Querying the facility
    facility = Facility.query.filter_by(id=data['facility_id']).first()
    if facility is None:
        return {"message": "Error: facility is invalid"}

    # Converting the start and end time strings to datetime objects
    start = datetime.time(int(data['start_time'][0:2]), int(data['start_time'][3:5]), int(data['start_time'][6:8]))
    end = datetime.time(int(data['end_time'][0:2]), int(data['end_time'][3:5]), int(data['end_time'][6:8]))

    # Creating and adding the event to the database
    event = Event(data['name'], start, end, data['bookable'], data['day'], data['facility_id'])
    db.session.add(event)
    db.session.commit()

    return {"message": "Success", "id": event.id}

# Route to remove an event
@event_api.route('/remove-event', methods=['GET', 'POST'])
def remove_event():
    # get the data from the request
    data = request.get_json()

    # Getting data from the request
    if "id" in data:
        event = Event.query.filter_by(id=data['id']).first()
        if event is None:
            return {"message": "Error: Event does not exist"}
        db.session.delete(event)
        db.session.commit()
        return {"message": "Success"}
    return {"message": "Error: No event id provided"}


# Route to request a single event
@event_api.route('/request-event', methods=['GET', 'POST'])
def request_event():
    # get the data from the request
    data = request.get_json()

    # Checking for data validity
    if "id" in data:
        event = Event.query.filter_by(id=data['id']).first()
        if event is None:
            return {"message": "Error: Event does not exist"}
        
        # Creating a dictionary of event details
        event_dict = {
            'id': event.id,
            'name': event.name,
            'facility_id': event.facility_id,
            'start_time': event.start_time.isoformat(),
            'end_time': event.end_time.isoformat(),
            'bookable': event.bookable,
            'day': event.day
        }
        return {"message": "Success", "event": event_dict}
    return {"message": "Error: No event id provided"}


# Route to request all events
@event_api.route('/request-events', methods=['GET', 'POST'])
def request_events():
    # Query all events from the database
    events = Event.query.all()

    # If no events exist, return an error message
    if events is None:
        return {"message": "Error: No events exist"}
    
    # Create an empty list to store dictionaries for each event
    events_list = []

    # Loop through the events and create a dictionary for each one
    for event in events:
        event_dict = {
            'id': event.id,
            'name': event.name,
            'facility_id': event.facility_id,
            'start_time': event.start_time.isoformat(),
            'end_time': event.end_time.isoformat(),
            'bookable': event.bookable,
            'day': event.day
        }

        # Append the event dictionary to the list
        events_list.append(event_dict)

    # Return a dictionary containing the list of events
    return {"events": events_list}
