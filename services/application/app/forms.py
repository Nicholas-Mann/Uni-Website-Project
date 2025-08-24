# ///////////////////////////////////////////////////////////////////////////
# @file: forms.py
# @time-created: 2023/02/24
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
from flask import (g,
                   session)
from flask_wtf import FlaskForm
from wtforms import (StringField,
                     IntegerField,
                     BooleanField,
                     SubmitField,
                     DateField,
                     TimeField,
                     PasswordField,
                     EmailField,
                     FloatField, SelectField)
from wtforms.validators import (ValidationError,
                                DataRequired,
                                Email,
                                Length,
                                EqualTo)
from re import search
import requests
import datetime
# ///////////////////////////////////////////////////////////////////////////


class SignUpForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(min=2, max=20)])
    email = EmailField('Email', validators=[DataRequired(), Email(), Length(min=4, max=50)])
    phone = StringField('Phone Number', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8, max=120)])
    confirmPassword = PasswordField('Confirm Password', validators=[DataRequired(), Length(min=8, max=120), EqualTo("password", "Passwords must match.")])

    def validate_email(self, form):
        """
        send a request to the account service to 
        check if the email is already in use
        """
        res = requests.post(
            "http://account:9001/request-by-email",
            json={'email': form.data}
        )
        user = res.json()['user']
        if user is not None:
            raise ValidationError("This email is already in use.")

    def validate_phone(self, form):
        """
        Regular Expression for UK phone number adopted from
        https://www.regextester.com/104299
        """
        regex = "((\+44(\s\(0\)\s|\s0\s|\s)?)|0)?\d{4}(\s)?\d{6}"
        if not search(regex, form.data):
            raise ValidationError('Please enter a valid UK phone number.')
        res = requests.post(
            "http://account:9001/request-by-phone",
            json={'phone': form.data}
        )
        user = res.json()['user']
        if user is not None:
            raise ValidationError("This phone number is taken.")

    def validate_password(self, form):
        """
        Regular Expression for password consisting of at least 8 characters,
        at least one letter, one number and one special character
        adopted from
        https://stackoverflow.com/questions/19605150/regex-for-password-must-contain-at-least-eight-characters-at-least-one-number-a
        """
        regex = "^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*#?&\^])[A-Za-z\d@$!%*#?&\^]{8,}$"
        if not search(regex, form.data):
            raise ValidationError("Password must be at least 8 characters with one letter,"
                                  "one number and one special character.")


class LoginForm(FlaskForm):
    email = EmailField('Email', validators=[DataRequired(), Email(), Length(min=4, max=50)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8, max=120)])


class ActivityForm(FlaskForm):
    name_Activity = StringField('Activity Name', validators=[DataRequired(), Length(min=2, max=20)])


class FacilityForm(FlaskForm):
    name_Facility = StringField('Facility Name', validators=[DataRequired(), Length(min=2, max=20)])
    capacity = IntegerField('Capacity', validators=[DataRequired()])
    opening_time = TimeField('Opening Time', validators=[DataRequired()])
    closing_time = TimeField('Closing time', validators=[DataRequired()])
    session_duration = IntegerField('Session Duration', validators=[DataRequired()])
    slot_duration = IntegerField('Slot Duration', validators=[DataRequired()])


    def validate_name_Facility(self, name_Facility):
        regex = "^[a-zA-Z0-9 _]*$"
        if not search(regex, name_Facility.data):
            raise ValidationError('Facility name can only contain letters, numbers and underscores')
        if len(name_Facility.data) <= 3:
            raise ValidationError('Facility name must be at least 3 characters long')
        facilities = requests.get(
            "http://booking:9002/request-facilities"
        ).json()["facilities"]
        for facility in facilities:
            if facility["name"] == name_Facility.data:
                raise ValidationError("Facility name already exists")



    def validate_capacity(self, form):
        if form.data < 1:
            raise ValidationError("Capacity must be at least 1")
        elif form.data > 100:
            raise ValidationError("Capacity cannot be more than 100")


    def validate_opening_time(self, form):
        if form.data < datetime.time(8, 0, 0):
            raise ValidationError("Opening time must be after  8:00 AM")
        elif form.data > datetime.time(22, 0, 0):
            raise ValidationError("Opening time must be before  10:00 PM")
        elif form.data >= self.closing_time.data:
            raise ValidationError("Opening time must be before closing time")
        


    def validate_closing_time(self, form):
        if form.data < datetime.time(8, 0, 0):
            raise ValidationError("Closing time must be after 8:00 AM")
        elif form.data > datetime.time(22, 0, 0):
            raise ValidationError("Closing time must be before 10:00 PM")
        elif form.data <= self.opening_time.data:
            raise ValidationError("Closing time must be after opening time")

         

    def validate_session_duration(self, form):
        if form.data <= 0:
            raise ValidationError('Session duration must be greater than 0')
        elif form.data > 240:
            raise ValidationError('Session duration cannot exceed 4 hours')


    def validate_slot_duration(self, form):
        if form.data <= 0:
            raise ValidationError('Slot duration must be greater than 0')
        elif form.data > self.session_duration.data:
            raise ValidationError('Slot duration cannot be longer than session duration') 




class EventForm(FlaskForm):
    name_Event = StringField('Event Name', validators=[DataRequired(), Length(min=2, max=100)])
    start_time = TimeField('Start Time', validators=[DataRequired()])
    end_time = TimeField('End Time', validators=[DataRequired()])
    day = StringField('Day', validators=[DataRequired(), Length(min=2, max=15)])
    facility_id = IntegerField('Facility ID', validators=[DataRequired()])


    def validate_name_Event(self, form):
        if not form.data.isalnum():
            raise ValidationError('Event name can only contain alphanumeric characters.')

        

    def validate_start_time(self, form):
        if form.data < datetime.time(8, 0, 0):
            raise ValidationError("Start time must be after 8:00 AM")
        elif form.data > datetime.time(22, 0, 0):
            raise ValidationError("Start time must be before 10:00 PM")
        elif form.data >= self.end_time.data:
            raise ValidationError("Start time must be before end time")
        
   

    def validate_end_time(self, form):
        if form.data < datetime.time(8, 0, 0):
            raise ValidationError("End time must be after 8:00 AM")
        elif form.data > datetime.time(22, 0, 0):
            raise ValidationError("End time must be before 10:00 PM")
        elif form.data <= self.start_time.data:
            raise ValidationError("End time must be after start time")

        

    def validate_bookable(self, form):
        if form.data and not self.facility_id.data:
            raise ValidationError('Bookable events must be associated with a facility.')
        
 
    def validate_day(self, day):
        days_of_week = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        if day.data not in days_of_week:
            raise ValidationError('Please enter a valid day of the week: ' + ', '.join(days_of_week))
                


class AccountForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(min=2, max=20)])
    email = EmailField('Email', validators=[DataRequired(), Email(), Length(min=4, max=50)])
    phone = StringField('Phone Number', validators=[DataRequired()])

    def validate_email(self, form):
        """
        send a request to the account service to 
        check if the email is already in use
        """
        res = requests.post(
            "http://account:9001/request-by-email",
            json={'email': form.data}
        )
        user = res.json()['user']
        if 'current-user' in session:
            if user is not None and user['email'] != session['current-user']['email']:
                raise ValidationError("This email is already in use.")
        elif user is not None and user['email'] != g.user['email']:
            raise ValidationError("This email is already in use.")

    def validate_phone(self, form):
        """
        Regular Expression for UK phone number adopted from
        https://www.regextester.com/104299
        """
        regex = "((\+44(\s\(0\)\s|\s0\s|\s)?)|0)?\d{4}(\s)?\d{6}"
        if not search(regex, form.data):
            raise ValidationError('Please enter a valid UK phone number.')
        res = requests.post(
            "http://account:9001/request-by-phone",
            json={'phone': form.data}
        )
        user = res.json()['user']
        if 'current-user' in session:
            if user is not None and user['phone'] != session['current-user']['phone']:
                raise ValidationError("This phone number is taken.")
        elif user is not None and user['phone'] != g.user['phone']:
            raise ValidationError("This phone number is taken.")

