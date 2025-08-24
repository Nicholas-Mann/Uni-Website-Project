# ///////////////////////////////////////////////////////////////////////////
import datetime
import math
# ///////////////////////////////////////////////////////////////////////////
from app.models import Event, Facility, BookingSlot, Booking, FacilityCost, MiscCost
from sqlalchemy import desc, asc, and_
from app import db
# ///////////////////////////////////////////////////////////////////////////


def create_table_entry(facility, booking_slot, users_bookings):
    # This function creates a dictionary representing a booking slot that can be easily displayed in a table

    slot = {}

    if booking_slot is None:
        slot['tag'] = 'Unavailable'
        return slot
    
    # Check if the booking slot has any bookings for a user
    for booking in users_bookings:
        if booking_slot.id == booking.id_booking_slot:
            slot['tag'] = 'Booked'
            return slot
        
    # If the booking slot is not already booked by the user, create a dictionary for the booking slot
    slot['id'] = booking_slot.id
    slot['capacity'] = facility.capacity
    slot['duration'] = facility.slot_duration
    slot['booked'] = booking_slot.booked
    slot['start_time'] = booking_slot.time.isoformat()
    slot['colour'] = get_slot_colour(booking_slot.booked, facility.capacity)

    # if the booking slot is for an event, add the event information
    if booking_slot.event_id is not None:
        event = Event.query.filter_by(id=booking_slot.event_id).first()
        null_date = datetime.datetime(1, 1, 1, 0, 0, 0)
        duration = datetime.datetime.combine(null_date, event.end_time) - \
                   datetime.datetime.combine(null_date, event.start_time)
        slots_to_skip = duration.total_seconds() / (facility.slot_duration * 60)
        if event.bookable:
            slot['tag'] = 'Event'
            slot['event_name'] = event.name
            slot['event_duration'] = slots_to_skip
            return slot
        else:
            slot['tag'] = 'Event (Not Bookable)'
            slot['event_name'] = event.name
            slot['event_duration'] = slots_to_skip
            return slot
        
    # If the booking slot is not for an event, check if it is for general use or unavailable        
    if facility.general_use:
        slot['tag'] = 'General Use'
        return slot
    slot['tag'] = 'Unavailable'
    return slot


def update_facility_bookings(facility, changed_booking_slot):
    # This function updates the number of bookings for a facility on a given date after a booking slot is changed
    booking_slots = BookingSlot.query.filter_by(facility_id=facility.id, date=changed_booking_slot.date).order_by(BookingSlot.time).all()
    facility = Facility.query.filter_by(id=facility.id).first()
    number_of_slots = math.floor((facility.session_duration / facility.slot_duration) - 1)
    booked_count = []

    # Count the number of bookings for each booking slot
    for slot in range(len(booking_slots)):
        booked_count.append(Booking.query.filter_by(id_booking_slot=booking_slots[slot].id).count())

    # Update the number of bookings for each booking slot based on the number of bookings in nearby booking slots
    for slot in range(len(booking_slots)):
        count = 0
        for i in range(-number_of_slots, number_of_slots + 1):
            if slot + i < 0 or slot + i >= len(booking_slots):
                continue
            count += booked_count[slot + i]
        booking_slots[slot].booked = count
    db.session.commit()




def get_slot_colour(bookings, capacity):
        # Calculates the colour of the slot based on the number of bookings and the capacity of the facility
        # Calculate the percentage of the facility that is booked
    percentage = bookings / capacity
    colour = percentage * 255
    colour = int(colour)
    return "rgba(" + str(colour) + ", " + str(255 - colour) + ", 0, 0.5)"


def create_test_data():
    # create the starting database for testing

    # Creating the facilities
    if Facility.query.count() == 0:
        swimming = Facility("Swimming Pool", 30, datetime.time(8, 0, 0), datetime.time(20, 0, 0), 60, 30, True)
        fitness = Facility("Fitness Room", 35, datetime.time(8, 0, 0), datetime.time(22, 0, 0), 60, 30, True)
        sc1 = Facility("Squash Court 1", 4, datetime.time(8, 0, 0), datetime.time(22, 0, 0), 60, 60, True)
        sc2 = Facility("Squash Court 2", 4, datetime.time(8, 0, 0), datetime.time(22, 0, 0), 60, 60, True)
        hall = Facility("Sports Hall", 22, datetime.time(8, 0, 0), datetime.time(22, 0, 0), 60, 60, False)
        climbing = Facility("Climbing Wall", 22, datetime.time(10, 0, 0), datetime.time(20, 0, 0), 60, 30, True)
        studio = Facility("Studio", 25, datetime.time(8, 0, 0), datetime.time(22, 0, 0), 60, 60, False)

        # Adding the instances to the session
        db.session.add(swimming)
        db.session.add(fitness)
        db.session.add(sc1)
        db.session.add(sc2)
        db.session.add(hall)
        db.session.add(climbing)
        db.session.add(studio)

    # Adding events
    if Event.query.count() == 0:
        pilates = Event("Pilates", datetime.time(18, 0, 0), datetime.time(19, 0, 0), True, "Monday", 7)
        aerobics1 = Event("Aerobics", datetime.time(10, 0, 0), datetime.time(11, 0, 0), True, "Tuesday", 7)
        aerobics2 = Event("Aerobics", datetime.time(19, 0, 0), datetime.time(20, 0, 0), True, "Thursday", 7)
        aerobics3 = Event("Aerobics", datetime.time(10, 0, 0), datetime.time(11, 0, 0), True, "Saturday", 7)
        yoga1 = Event("Yoga", datetime.time(19, 0, 0), datetime.time(20, 0, 0), True, "Friday", 7)
        yoga2 = Event("Yoga", datetime.time(9, 0, 0), datetime.time(10, 0, 0), True, "Sunday", 7)

        # Adding the instances to the session
        db.session.add(pilates)
        db.session.add(aerobics1)
        db.session.add(aerobics2)
        db.session.add(aerobics3)
        db.session.add(yoga1)
        db.session.add(yoga2)

        # Creating and adding team events
        swimming_team1 = Event("Swimming Team", datetime.time(8, 0, 0), datetime.time(10, 0, 0), False, "Friday", 1)
        swimming_team2 = Event("Swimming Team", datetime.time(8, 0, 0), datetime.time(10, 0, 0), False, "Sunday", 1)
        hall1 = Event("Sports Hall", datetime.time(19, 0, 0), datetime.time(20, 0, 0), False, "Thursday", 5)
        hall2 = Event("Sports Hall", datetime.time(9, 0, 0), datetime.time(11, 0, 0), False, "Saturday", 5)

        # Adding the instances to the session
        db.session.add(swimming_team1)
        db.session.add(swimming_team2)
        db.session.add(hall1)
        db.session.add(hall2)

    # Adding facility costs 
    if FacilityCost.query.count() == 0:
        swimming_cost = FacilityCost(4.99, 1, 'price_1Mr17OC1NwP1lP0CkclM1Ovy', 'prod_NcFcF04sPneIzv')
        fitness_cost = FacilityCost(4.99, 2, 'price_1Mr7htC1NwP1lP0Co2py9rah', 'prod_NcMQ4WpsGlKg6K')
        sc1_cost = FacilityCost(4.99, 3, 'price_1Mr7j9C1NwP1lP0CMwhdmo42', 'prod_NcMSKgEGi8f3Ma')
        sc2_cost = FacilityCost(4.99, 4, 'price_1Mr7j9C1NwP1lP0CMwhdmo42', 'prod_NcMSKgEGi8f3Ma')
        hall_cost = FacilityCost(4.99, 5, 'price_1Mr7jlC1NwP1lP0Cae1qFSzB', 'prod_NcMSq0lqQ7rSss')
        climbing_cost = FacilityCost(6.99, 6, 'price_1Mr7kXC1NwP1lP0CWh7m2jw5', 'prod_NcMThElx2OExVU')
        studio_cost = FacilityCost(8.99, 7, 'price_1MrNWZC1NwP1lP0CSPe0112a', 'prod_NcMTov64ouTLK1')

        # Adding the instances to the session
        db.session.add(swimming_cost)
        db.session.add(fitness_cost)
        db.session.add(sc1_cost)
        db.session.add(sc2_cost)
        db.session.add(hall_cost)
        db.session.add(climbing_cost)
        db.session.add(studio_cost)

    # Adding miscellaneous costs
    if MiscCost.query.count() == 0:
        monthly_membership = MiscCost(35)
        yearly_membership = MiscCost(300)
        discount = MiscCost(15)

        # Adding the instances to the session
        db.session.add(monthly_membership)
        db.session.add(yearly_membership)
        db.session.add(discount)

    # Committing changes to the database
    db.session.commit()

    return {"message": "Created"}
