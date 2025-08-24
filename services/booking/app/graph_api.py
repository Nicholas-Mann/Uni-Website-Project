# ///////////////////////////////////////////////////////////////////////////
# @file: graph_api.py
# @time-created: 2023/02/24
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
# from booking import app
from flask import Blueprint, request, session, jsonify
from flask_dance.consumer import requests
from app import db, app
from app.models import (Booking,
                        Facility,
                        BookingSlot,
                        Event,
                        FacilityCost,
                        MiscCost)
from sqlalchemy import desc, asc, and_
import datetime, time
import math
from app.booking_helper import (create_table_entry,
                                create_test_data,
                                get_slot_colour,
                                update_facility_bookings)


graph_api = Blueprint('graph_api', __name__)


@graph_api.route('/usage-graph', methods=['GET'])
def get_usage_graph():
        # Get the start of the current week
    start_of_week = datetime.datetime.now() - \
                    datetime.timedelta(days=datetime.datetime.now().weekday())
    
    # Get all bookings for this week
    bookings = Booking.query.join(BookingSlot, Booking.id_booking_slot == BookingSlot.id)\
        .join(Facility, BookingSlot.facility_id == Facility.id).filter(
        and_(BookingSlot.date >= start_of_week.date(),
        BookingSlot.date <= start_of_week.date() + datetime.timedelta(days=7)))
    
    # Get all facilities
    facilities = Facility.query.all()

    # Calculate usage for each facility
    facility_usage = []
    for facility in facilities:
        # Count the number of bookings for this facility
        facility_usage.append(bookings.filter(BookingSlot.facility_id == facility.id).count())

    # Get the start of the week (Monday) by subtracting the current day's weekday number from the current date
    start_of_week = datetime.datetime.now() - \
                    datetime.timedelta(days=datetime.datetime.now().weekday())

    # Query all bookings for activities for this week
    bookings_activity = Booking.query.join(BookingSlot, Booking.id_booking_slot == BookingSlot.id)\
        .join(Event, BookingSlot.event_id == Event.id).filter(
        # Ensure booking slot date is equal to or after the start of the week
        and_(BookingSlot.date >= start_of_week.date(),  
        # Ensure booking slot date is equal to or before the end of the week
        BookingSlot.date <= start_of_week.date() + datetime.timedelta(days=7))) 

    
    # Get all events
    events = Event.query.all()

    # Calculate usage for each activity
    event_names = set()
    for event in events:
        event_names.add(event.name)

    activity_usage = []
    for name in event_names:
        # Count the number of bookings for this activity
        print(name, flush=True)
        activity_usage.append(bookings_activity.filter(Event.name == name).count())
        
    # Return the usage data as a dictionary
    return {'facility': facility_usage, 'activity': activity_usage}
