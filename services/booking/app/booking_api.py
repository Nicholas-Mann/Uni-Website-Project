# ///////////////////////////////////////////////////////////////////////////
# @file: booking_api.py
# @time-created: 2023/02/24
# @purpose: This file contains the API endpoints related to booking operations.
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports section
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
import stripe
# ///////////////////////////////////////////////////////////////////////////

# Initialse the blueprint for booking API
booking_api = Blueprint('booking_api', __name__)

# Set the Stripe API key
stripe.api_key = app.config['STRIPE_SECRET_KEY']


# Route: /create-booking
# Methods: GET, POST
# Purpose: This route allows creating a booking.

@booking_api.route('/create-booking', methods=['GET', 'POST'])
def create_booking():
    # get the data from the request
    data = request.get_json()
    # Make the booking first to check if the event is over capacity
    # This makes sure that the event is not over capacity in the event where two people try to book at the same time
    # In the worst case both bookings will be rejected and they will have to try again
    # This prevents the event from being ever over capacity
    if "booking_slot_ids" not in data:
        return {"message": "Error: No booking slot id provided"}
    if "user_id" not in data:
        return {"message": "Error: No user id provided"}
        # Iterate through the booking_slot_ids and create a booking
    for booking_slot_id in data['booking_slot_ids']:
        # check if the slot exists
        slot = BookingSlot.query.filter_by(id=booking_slot_id).first()
        if slot is None:
            return {"message": "Error: Booking slot does not exist " + str(booking_slot_id)}
        # create a booking
        booking = Booking(data['user_id'], booking_slot_id, datetime.datetime.now().date(),
                          datetime.datetime.now().time())
        db.session.add(booking)
        db.session.commit()
        facility = slot.facility
        update_facility_bookings(facility, slot)

    # check if the event is over capacity
    for booking_slot_id in data['booking_slot_ids']:
        slot = BookingSlot.query.filter_by(id=booking_slot_id).first()
        if slot is None:
            return {"message": "Error: Booking slot does not exist"}
        facility = Facility.query.filter_by(id=slot.facility_id).first()
        if slot.booked >= facility.capacity:
            # remove the booking
            for b in data['booking_slot_ids']:
                Booking.query.filter_by(booking_slot_id=b).delete()
                update_facility_bookings(facility, slot)
            db.session.commit()
            return {"message": "Error: Event is over capacity"}

    return {"message": "Success"}


# Route: /remove-booking
# Methods: GET, POST
# Purpose: This route allows removing a booking.

@booking_api.route('/remove-booking', methods=['GET', 'POST'])
def remove_booking():
    # get the data from the request
    data = request.get_json()
    if "booking_slot_ids" in data:
        if "user_id" in data:
                # Check if booking_slot_ids and user_id are provided
            for booking_slot_id in data['booking_slot_ids']:
                booking = Booking.query.filter_by(id_booking_slot=booking_slot_id, id_user=data['user_id']).first()
                # Get the booking
                if booking is None:
                    return {"message": "Error: Booking does not exist"}
                
                # Check if the booking is in the past
                if booking.booking_slot.date < datetime.datetime.now().date() or (
                        booking.booking_slot.date == datetime.datetime
                        .now().date() and booking.booking_slot.time < datetime.datetime.now().time()):
                    return {"message": "Error: Booking is in the past"}
                # Update facility bookings and delete the booking
                update_facility_bookings(booking.booking_slot.facility, booking.booking_slot)
                db.session.delete(booking)
                db.session.commit()

            return {"message": "Success"}
        
        return {"message": "Error: No user id provided"}
    
    # Check if id is provided
    if "id" in data:
        # Get the booking
        booking = Booking.query.filter_by(id=data['id']).first()
        if booking is None:
            return {"message": "Error: Booking does not exist"}
        
        # Check if the booking is in the past
        if booking.booking_slot.date < datetime.datetime.now().date() or (booking.booking_slot.date == datetime.datetime
                .now().date() and booking.booking_slot.time < datetime.datetime.now().time()):
            return {"message": "Error: Booking is in the past"}
        
        # Update facility bookings and delete the booking
        update_facility_bookings(booking.booking_slot.facility, booking.booking_slot)
        db.session.delete(booking)
        db.session.commit()
        return {"message": "Success"}
    return {"message": "Error: No booking id provided"}


# Route: /request-bookings
# Methods: GET, POST
# Purpose: This route allows requesting bookings based on various filters.

@booking_api.route('/request-bookings', methods=['GET', 'POST'])
def request_bookings():
    # get the data from the request
    data = request.get_json()

    # Check if id is provided
    if "id" in data:
        bookings = Booking.query.filter_by(id=data['id']).all()
        if bookings is None:
            return {"message": "Error: Booking does not exist"}
        
        # formatting to json
        bookings_dict = {
            "id": bookings.id,
            "user_id": bookings.user_id,
            "booking_slot_id": bookings.booking_slot_id,
        }
        return {"bookings": bookings_dict}
    
    # Check if user_id is provided
    elif "user_id" in data:
        bookings = Booking.query.filter(Booking.id_user == data["user_id"]).join(BookingSlot). \
            filter(BookingSlot.date >= datetime.datetime.now().date()).order_by(BookingSlot.date)\
            .order_by(BookingSlot.time).all()
        
        # formatting to json
        bookings_dict = []
        for booking in bookings:
            # Skip bookings in the past
            if booking.booking_slot.date < datetime.datetime.now().date() or \
                    (booking.booking_slot.date == datetime.datetime.now().date() and
                     booking.booking_slot.time < datetime.datetime.now().time()):
                continue

             # Get slot time and append the booking information to the bookings_dict
            slot_time = datetime.datetime.combine(datetime.datetime(1, 1, 1, 0, 0, 0), booking.booking_slot.time)
            bookings_dict.append({
                "id": booking.id,
                "facility_name": booking.booking_slot.facility.name,
                "slot_date": booking.booking_slot.date.strftime('%a %d %b'),
                "slot_start_time": booking.booking_slot.time.strftime('%H:%M'),
                "slot_end_time": (slot_time + datetime.timedelta(
                    minutes=booking.booking_slot.facility.session_duration)).time().strftime('%H:%M'),
                "booking_slot_id": booking.id_booking_slot,
            })
        return {"bookings": bookings_dict}
    
    # Check if booking_slot_id is provided
    elif "booking_slot_id" in data:
        bookings = Booking.query.filter_by(booking_slot_id=data['booking_slot_id']).all()
        if bookings is None:
            return {"message": "Error: Booking does not exist"}
        
        # formatting to json
        bookings_dict = []
        for booking in bookings:
            bookings_dict.append({
                "id": booking.id,
                "user_id": booking.user_id,
                "booking_slot_id": booking.booking_slot_id,
            })
        return {"bookings": bookings_dict}
    
    # Check if date is provided
    elif "date" in data:
        bookings = Booking.query.filter_by(date=data['date']).all()
        if bookings is None:
            return {"message": "Error: Booking does not exist"}
        
        # formatting to json
        bookings_dict = {}
        for booking in bookings:
            bookings_dict[booking.id] = {
                "id": booking.id,
                "user_id": booking.user_id,
                "booking_slot_id": booking.booking_slot_id,
                "date": booking.date,
                "time": booking.time
            }
        return {"bookings": bookings_dict}
    return {"message": "Error: No valid filter provided"}


@booking_api.route('/request-facility-pricing', methods=['GET', 'POST'])
def request_facility_pricing():
        # Query all facility costs
    cost = FacilityCost.query.all()
    cost_dict = []
    # Loop through costs and add them to the cost_dict
    for c in cost:
        cost_dict.append({
            "id": c.id,
            "facility_name": c.facility.name,
            "facility_id": c.facility_id,
            "cost": c.cost,
            "stripe_price_id": c.stripe_price_id,
        })
    return {"cost": cost_dict}


@booking_api.route('/update-facility-pricing', methods=['GET', 'POST'])
def set_facility_pricing():
    # get the data from the request
    data = request.get_json()
    cost = data['cost']
    # Loop through the costs and update them
    for c in cost:
        facility_cost = FacilityCost.query.filter_by(facility_id=c['facility_id']).first()
        if facility_cost.cost != float(c['cost']):
            facility_cost.cost = float(c['cost'])
            # change stripe price
            stripe_price = stripe.Price.create(
                unit_amount=int(c['cost'] * 100),
                currency='gbp',
                product=facility_cost.stripe_product_id,
                active=True,
            )
            stripe.Price.modify(
                facility_cost.stripe_price_id,
                active=False,
            )
            facility_cost.stripe_price_id = stripe_price.id
        if facility_cost.stripe_price_id != c['stripe_price_id']:
            facility_cost.stripe_price_id = c['stripe_price_id']
            stripe_price = stripe.Price.retrieve(facility_cost.stripe_price_id)
            facility_cost.cost = stripe_price["unit_amount"] / 100
    db.session.commit()
    return request_facility_pricing()


@booking_api.route('/request-misc-pricing', methods=['GET', 'POST'])
def request_misc_pricing():
    # Query all misc costs
    cost = MiscCost.query.all()
    cost_dict = {
        "monthly_membership": cost[0].cost,
        "annual_membership": cost[1].cost,
        "discount": cost[2].cost,
    }
    return cost_dict


@booking_api.route('/update-misc-pricing', methods=['GET', 'POST'])
def set_misc_pricing():
    # get the data from the request
    data = request.get_json()
    cost = MiscCost.query.all()
    cost[0].cost = float(data['monthly_membership'])
    cost[1].cost = float(data['annual_membership'])
    cost[2].cost = float(data['discount'])
    db.session.commit()
    return {"message": "Success"}


@booking_api.route('/create-booking-slot', methods=['GET', 'POST'])
def create_booking_slot():
    # get the data from the request
    data = request.get_json()
    if "event_id" not in data:
        return {"message": "Error: No event id provided"}
    if "date" not in data:
        return {"message": "Error: No date provided"}
    if "time" not in data:
        return {"message": "Error: No time provided"}
    # check if the event exists
    facility = Facility.query.filter_by(id=data['facility_id']).first()
    if facility is None:
        return {"message": "Error: Event does not exist"}
    # create a booking slot
    booking_slot = BookingSlot(data['facility_id'], None, data['date'], data['time'])
    db.session.add(booking_slot)
    db.session.commit()
    return {"message": "Success", "id": booking_slot.id}


@booking_api.route('/remove-booking-slot', methods=['GET', 'POST'])
def remove_booking_slot():
    # get the data from the request
    data = request.get_json()
    if "id" in data:
        booking_slot = BookingSlot.query.filter_by(id=data['id']).first()
        if booking_slot is None:
            return {"message": "Error: Booking slot does not exist"}
        # Delete the booking slot
        db.session.delete(booking_slot)
        db.session.commit()
        return {"message": "Success"}
    return {"message": "Error: No booking slot id provided"}


@booking_api.route('/show-booking-availability', methods=['GET', 'POST', 'OPTIONS'])
def show_booking_availability():
    data = request.get_json()
    # creates the test data if it does not exist
    create_test_data()
    # Creating the booking slots for the next 14 days
    create_booking_slots()

    # check for valid facility
    if "facility_id" not in data:
        return {"message": "Error: No facility id provided"}
    
    # check for valid date
    if "date" not in data:
        return {"message": "Error: No date provided"}
    
    # check for valid range
    if "range" not in data:
        number_of_days = 7
    else:
        number_of_days = int(data["range"])

    # get facility from database
    facility = Facility.query.filter(Facility.id == data["facility_id"]).first()
    if facility is None:
        return {"message": "Error: Facility does not exist"}
    
    # get users booking
    if not data["user_id"] == "":
        users_bookings = Booking.query.filter(and_(Booking.id_user == data['user_id'],
                                                   Booking.date > datetime.datetime.now() -
                                                   datetime.timedelta(14))).all()
    # create veritable needed for the function
    null_date = datetime.datetime(1, 1, 1, 0, 0, 0)
    opening_time = datetime.datetime.combine(null_date, facility.opening_time)
    closing_time = datetime.datetime.combine(null_date, facility.closing_time)
    number_of_slots = math.floor((closing_time - opening_time).total_seconds() / (facility.slot_duration * 60))
    start_of_week = datetime.datetime.strptime(str(data["date"]), "%Y-%m-%d")

    # build the table
    table = []

    # Creating the times for the table
    day = []

    for t in range(math.floor(number_of_slots)):
        day.append({"start_time": (opening_time + t * facility.slot_duration * datetime.timedelta(
            minutes=1)).time().isoformat(), "tag": "Label"})
    table.append(day)

    # Creating the days for the table
    for i in range(number_of_days):
        day = []
        date = start_of_week + datetime.timedelta(days=i)
        
        # Check if the date is before today
        if date.date() < datetime.datetime.now().date():
            # Date is before today, fill the day with unavailable slots
            for t in range(number_of_slots):
                day.append(create_table_entry(facility, None, users_bookings))
                
        # Check if the date is today
        elif date.date() == datetime.datetime.now().date():
            # Date is today, get all booking slots for the facility and date
            times = BookingSlot.query.filter(
                and_(BookingSlot.date == (start_of_week + datetime.timedelta(days=i)).date(),
                     BookingSlot.facility_id == facility.id)).order_by(asc(BookingSlot.time)).all()
            for t in times:
                # Check if the booking slot time is in the past
                if t.time < datetime.datetime.now().time():
                    day.append(create_table_entry(facility, None, users_bookings))
                    if t.event_id is not None:
                        event = Event.query.filter_by(id=t.event_id).first()
                        null_date = datetime.datetime(1, 1, 1, 0, 0, 0)
                        duration = datetime.datetime.combine(null_date, event.end_time) - \
                                   datetime.datetime.combine(null_date, event.start_time)
                        slots_to_skip = duration.total_seconds() / (facility.slot_duration * 60)
                        # Mark slots as unavailable during the event
                        for s in range(int(slots_to_skip) - 1):
                            day.append({"tag": "Unavailable"})
                else:
                    slot = create_table_entry(facility, t, users_bookings)
                    if slot['tag'] == "Event":
                        # Mark slots as "Skip" during the event
                        for s in range(int(slot['event_duration']) - 1):
                            day.append({"tag": "Skip"})
                    elif slot['tag'] == "Event (Not Bookable)":
                        slot['tag'] = "Unavailable"
                        # Mark slots as unavailable during the event
                        for s in range(int(slot['event_duration']) - 1):
                            day.append({"tag": "Unavailable"})
                    day.append(slot)
                    
        # Check if the date is within the next two weeks
        elif date.date() < datetime.datetime.now().date() + datetime.timedelta(days=14):
            # Date is within the next two weeks, get all booking slots for the facility and date
            times = BookingSlot.query.filter(
                and_(BookingSlot.date == (start_of_week + datetime.timedelta(days=i)).date(),
                     BookingSlot.facility_id == facility.id)).order_by(asc(BookingSlot.time)).all()
            for t in times:
                slot = create_table_entry(facility, t, users_bookings)
                if slot['tag'] == "Event":
                    # Mark slots as "Skip" during the event
                    for s in range(int(slot['event_duration']) - 1):
                        day.append({"tag": "Skip"})
                elif slot['tag'] == "Event (Not Bookable)":
                    slot['tag'] = "Unavailable"
                    # Mark slots as unavailable during the event
                    for s in range(int(slot['event_duration']) - 1):
                        day.append({"tag": "Unavailable"})
                day.append(slot)
        else:
            # Date is after two weeks, fill the day with unavailable slots
            for t in range(number_of_slots):
                day.append(create_table_entry(facility, None, users_bookings))
                # Append the day to the table
        table.append(day)

    # Return the table as a dictionary
    return {"table": table}


@booking_api.route('/show_shopping_basket', methods=['GET', 'POST'])
def show_shopping_basket():
    # Get the data from the request
    data = request.get_json()

    # Check if booking_slot_ids are present in the request data
    if "booking_slot_ids" not in data:
        return {"message": "Error: No booking id provided"}

    # Initialize an empty list to store the basket items
    basket = []

    # Iterate through the booking_slot_ids provided in the request data
    for booking_slot_id in data["booking_slot_ids"]:
        # Query the booking slot using the booking_slot_id
        booking_slot = BookingSlot.query.filter(BookingSlot.id == booking_slot_id).first()

        # Check if the booking slot exists, if not return an error message
        if booking_slot is None:
            return {"message": "Error: Booking slot does not exist"}

        # Get the slot time from the booking slot
        slot_time = datetime.datetime.combine(datetime.datetime(1, 1, 1, 0, 0, 0), booking_slot.time)

        # Initialize an empty dictionary to store the slot details
        slot = {}

        # Check if the booking slot has an event, if so set the slot name to the event name, otherwise use the facility name
        if booking_slot.event is not None:
            slot["name"] = booking_slot.event.name
        else:
            slot["name"] = booking_slot.facility.name

        # Add the date, start time, and end time of the slot to the dictionary
        slot["date"] = booking_slot.date.strftime('%a %d %b')
        slot["start_time"] = booking_slot.time.strftime('%H:%M')
        slot["end_time"] = (slot_time + datetime.timedelta(minutes=booking_slot.facility.session_duration)).time() \
            .strftime('%H:%M')

        # Add the duration and cost of the slot to the dictionary
        slot["duration"] = booking_slot.facility.session_duration
        slot_cost = FacilityCost.query.filter_by(facility_id=booking_slot.facility_id).first()
        slot["price"] = slot_cost.cost
        slot["price_id"] = slot_cost.stripe_price_id

        # Add the slot dictionary to the basket list
        basket.append(slot)

    # Return the basket list as a dictionary
    return {"basket": basket}



def create_booking_slots():
    # create booking slots for the next 14 days

    # get all the facilities
    facilities = Facility.query.all()

    for facility in facilities:
        # find the last booking slot created for this facility
        last_created = BookingSlot.query.filter_by(facility_id=facility.id).order_by(BookingSlot.date.desc()).first()

        if last_created is None:
            # if there are no booking slots for this facility, start from one day ago
            last_created = datetime.datetime.now() - datetime.timedelta(days=1)
        else:
            last_created = datetime.datetime.strptime(str(last_created.date), "%Y-%m-%d")

        # calculate the number of days between the last booking slot created and today, plus one extra day
        diff = (datetime.datetime.now() + datetime.timedelta(days=15) - last_created).days

        # get all the events for this facility
        events = Event.query.filter(Event.facility_id == facility.id).all()

        for i in range(1, diff):
            # calculate the date for this booking slot
            date = last_created + datetime.timedelta(days=i)

            # create a booking slots for each facility
            null_date = datetime.datetime(1, 1, 1, 0, 0, 0)
            opening_time = datetime.datetime.combine(null_date, facility.opening_time)
            closing_time = datetime.datetime.combine(null_date, facility.closing_time)

            open_duration = closing_time - opening_time
            number_of_slots = open_duration.total_seconds() / (facility.slot_duration * 60)

            t = 0
            while t < math.floor(number_of_slots):
                # calculate the time for this booking slot
                slot_time = opening_time + t * facility.slot_duration * datetime.timedelta(minutes=1)

                # Checking for events and adding them to the booking slots
                # This will only be run for newly created booking slots

                booked = False

                for event in events:
                    day = time.strptime(event.day, "%A").tm_wday
                    if day == date.weekday():
                        # The event is on this day
                        if event.start_time <= slot_time.time() < event.end_time:
                            # create a booking slot for this event
                            booking_slot = BookingSlot(facility.id, event.id, date, slot_time.time())
                            db.session.add(booking_slot)
                            # calculate the number of slots needed for the duration of the event
                            duration = datetime.datetime.combine(null_date, event.end_time) - \
                                       datetime.datetime.combine(null_date, event.start_time)
                            slots_to_skip = duration.total_seconds() / (facility.slot_duration * 60)
                            t += slots_to_skip
                            booked = True
                if booked is False:
                    # create a booking slot for this time slot
                    booking_slot = BookingSlot(facility.id, None, date, slot_time.time())
                    db.session.add(booking_slot)
                    t += 1

            db.session.commit()

    db.session.commit()
