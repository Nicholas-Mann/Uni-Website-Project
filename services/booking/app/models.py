# ///////////////////////////////////////////////////////////////////////////
# @file: models.py
# @time-created: 2023/02/24
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
from app import db
# ///////////////////////////////////////////////////////////////////////////


class Booking(db.Model):
    __tablename__ = 'booking'

    # __bind_key__ = 'booking_service'
    # Define columns
    id = db.Column(db.Integer, primary_key=True)  # booking_id
    id_user = db.Column(db.Integer)  # user_id
    id_booking_slot = db.Column(db.Integer, db.ForeignKey('booking_slot.id'))  # booking_slot_id
    date = db.Column(db.Date, nullable=False)  # date the booking was made
    time = db.Column(db.Time, nullable=False)  # time the booking was made

    # Define relationship to BookingSlot table
    # booking_slot = db.relationship('BookingSlot', backref=db.backref('booking', lazy='dynamic'))

    def __init__(self, id_user, id_booking_slot, date, time):
        # Initialize instance variables
        self.id_user = id_user
        self.id_booking_slot = id_booking_slot
        self.date = date
        self.time = time


class BookingSlot(db.Model):
    # name of the table in the database
    __tablename__ = 'booking_slot'
    # __bind_key__ = 'booking_slot_service'
    id = db.Column(db.Integer, primary_key=True)  # booking_slot_id
    facility_id = db.Column(db.Integer, db.ForeignKey('facility.id'))  # facility_id
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'))  # event_id
    booked = db.Column(db.Integer, nullable=False)  # booked
    date = db.Column(db.Date, nullable=False)  # date of the booking slot
    time = db.Column(db.Time, nullable=False)  # time of the booking slot
    # event = db.relationship('Event', backref=db.backref('booking_slot', lazy='dynamic'))
    booking = db.relationship('Booking', backref=db.backref('booking_slot'))

    def __init__(self, facility_id, event_id, date, time):
        #Initialises a new BookingSlot object.
        self.facility_id = facility_id  # The ID of the facility associated with the booking slot
        self.event_id = event_id  # The ID of the event associated with the booking slot, if applicable
        self.date = date  # The date of the booking slot
        self.time = time  # The start time of the booking slot
        # default number of bookings for a new slot is zero
        self.booked = 0


class Event(db.Model):
    __tablename__ = 'event'
    # __bind_key__ = 'event_service'

    # defining the fields of the table as class attributes
    id = db.Column(db.Integer, primary_key=True)  # event_id
    name = db.Column(db.String(30), nullable=False)  # name
    start_time = db.Column(db.Time, nullable=False)  # start_time
    end_time = db.Column(db.Time, nullable=False)  # end_time
    bookable = db.Column(db.Boolean, nullable=False)  # bookable
    day = db.Column(db.String(15), nullable=False)  # day

    # creating a foreign key relationship with the Facility model
    facility_id = db.Column(db.Integer, db.ForeignKey('facility.id'))  # facility_id

    # creating a one-to-many relationship with the BookingSlot model
    booking_slot = db.relationship('BookingSlot', backref=db.backref('event'))


    def __init__(self, name, start_time, end_time, bookable, day, facility_id):
        # initialising the fields with the values passed in as arguments
        self.name = name # name 
        self.start_time = start_time # start_time
        self.end_time = end_time # end_time
        self.bookable = bookable # bookable
        self.day = day # day
        self.facility_id = facility_id # facility_id


class Activity(db.Model):
    __tablename__ = 'activity'
     #a possible bind key for this model
    # __bind_key__ = 'activity_service' 
    id = db.Column(db.Integer, primary_key=True)  # activity_id
    name = db.Column(db.String(100), nullable=False)   # name of the activity

    # foreign key for the facility that hosts this activity
    facility_id = db.Column(db.Integer, db.ForeignKey('facility.id'))  # facility_id 

    def __init__(self, activity_name, facility_id):
        self.name = activity_name
        self.facility_id = facility_id


class Facility(db.Model):
    __tablename__ = 'facility'
    # __bind_key__ = 'facility_service'

    # Columns in facility table
    id = db.Column(db.Integer, primary_key=True)  # facility_id
    name = db.Column(db.String(30), nullable=False)  # name
    capacity = db.Column(db.Integer, nullable=False)  # capacity
    opening_time = db.Column(db.Time, nullable=False)  # opening_time
    closing_time = db.Column(db.Time, nullable=False)  # closing_time
    session_duration = db.Column(db.Integer, nullable=False)  # session_duration
    slot_duration = db.Column(db.Integer, nullable=False)  # slot_duration
    general_use = db.Column(db.Boolean, nullable=False)  # general_use
    event = db.relationship('Event', backref=db.backref('facility'))  # event
    activity = db.relationship('Activity', backref=db.backref('facility'))  # activity
    booking_slot = db.relationship('BookingSlot', backref=db.backref('facility'))  # booking_slot
    cost = db.relationship('FacilityCost', backref=db.backref('facility'))  # cost

    # Relationships with other tables
    def __init__(self, facility_name, capacity, opening_time, closing_time, session_duration, slot_duration,
                 general_use):
        
        self.name = facility_name # Name of the facility.
        self.capacity = capacity # Capacity of the facility.
        self.opening_time = opening_time # Opening time of the facility.
        self.closing_time = closing_time # Closing time of the facility.
        self.session_duration = session_duration # Duration of each session in minutes.
        self.slot_duration = slot_duration # Duration of each slot in minutes.
        self.general_use = general_use # Flag indicating whether the facility is for general use or not.


class FacilityCost(db.Model):
    __tablename__ = 'cost'
    # __bind_key__ = 'cost_service'
    id = db.Column(db.Integer, primary_key=True)  # cost_id # Unique identifier for cost
    cost = db.Column(db.Integer, nullable=False)  # Cost amount
    # Foreign key referencing Facility table
    facility_id = db.Column(db.Integer, db.ForeignKey('facility.id'))  # facility_id
    # Stripe price identifier
    stripe_price_id = db.Column(db.String(50), nullable=False)  # stripe_price_id
    # Stripe product identifier
    stripe_product_id = db.Column(db.String(50), nullable=False)  # stripe_product_id
    
    def __init__(self,
                 cost, 
                 facility_id, 
                 stripe_price_id, 
                 stripe_product_id):  # Stripe product ID associated with the facility
                # Constructor for FacilityCost class
        self.cost = cost
        self.facility_id = facility_id
        self.stripe_price_id = stripe_price_id
        self.stripe_product_id = stripe_product_id

class MiscCost(db.Model):
     # name of the table in the database
    __tablename__ = 'membership'
    # __bind_key__ = 'membership_service'
    id = db.Column(db.Integer, primary_key=True)  # membership_id
    cost = db.Column(db.Float, nullable=False)  # cost

    def __init__(self, cost):
        # set the cost of the item
        self.cost = cost 
