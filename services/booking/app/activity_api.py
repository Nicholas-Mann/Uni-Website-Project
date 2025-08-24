# ///////////////////////////////////////////////////////////////////////////
# @file: activity_api.py
# @time-created: 2023/02/25
# @purpose: This file defines the activity_api blueprint and its routes for
#           handling activity-related operations in the application.
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# import section
# from booking import app
from flask import Blueprint, request
from app import db
from app.models import Activity
import re
# ///////////////////////////////////////////////////////////////////////////


# Define the activity_api blueprint
activity_api = Blueprint('activity_api', __name__)

# Route: /create-activity
# Methods: GET, POST
# Purpose: This route allows the creation of a new activity.

@activity_api.route('/create-activity', methods=['GET', 'POST'])
def create_activity():
    # get the data from the request
    data = request.get_json()
    # checking if the activity name is valid
    if re.search(r'[a-zA-Z0-9]', data['name']) is None:
        return {"message": "Error: Activity name is invalid"}
    # checking if the activity already exists
    if Activity.query.filter_by(name=data['name']).first() is not None:
        return {"message": "Error: Activity already exists"}
    # creating the activity
    activity = Activity(data['name'])
    db.session.add(activity)
    db.session.commit()

    return {'message': 'success', "id": activity.id}


# Route: /remove-activity
# Methods: GET, POST
# Purpose: This route allows the removal of an existing activity by ID or name.

@activity_api.route('/remove-activity', methods=['GET', 'POST'])
def remove_activity():
    # get the data from the request
    data = request.get_json()
    # removing activity by id
    if "id" in data:
        # checking if the activity exists
        if Activity.query.filter_by(id=data['id']).first() is None:
            return {"message": "Error: Activity does not exist"}
        # removing the activity
        Activity.query.filter_by(id=data['id']).delete()
        db.session.commit()
        return {"message": "Success"}
    # removing activity by name
    if "name" in data:
        # checking if the activity exists
        if Activity.query.filter_by(name=data['name']).first() is None:
            return {"message": "Error: Activity does not exist"}
        # removing the activity
        Activity.query.filter_by(name=data['name']).delete()
        db.session.commit()
        return {"message": "Success"}
    return {"message": "Error: Invalid request"}


# Route: /request-activity
# Methods: GET, POST
# Purpose: This route allows the retrieval of an activity's information by ID or name.

@activity_api.route('/request-activity', methods=['GET', 'POST'])
def request_activity():
    # Get the data from the request
    data = request.get_json()

    # Get activity by id
    if "id" in data:
        # Check if the activity exists
        if Activity.query.filter_by(id=data['id']).first() is None:  
            return {"message": "Error: Activity does not exist"}
        # Get the activity
        activity = Activity.query.filter_by(id=data['id']).first()  
        # Create a dictionary with the activity's id and name
        activity_dict = {'id': activity.id, 'name': activity.name}  
         # Return the activity dictionary as a JSON response
        return {'activity': activity_dict} 

    # Get activity by name
    if "name" in data:
        # Check if the activity exists
        if Activity.query.filter_by(name=data['name']).first() is None:  
            return {"message": "Error: Activity does not exist"}
        # Get the activity
        activity = Activity.query.filter_by(name=data['name']).first()  
         # Create a dictionary with the activity's id and name
        activity_dict = {'id': activity.id, 'name': activity.name} 
        # Return the activity dictionary as a JSON response
        return {'activity': activity_dict}  
     # Return an error message if the request is invalid
    return {"message": "Error: Invalid request"} 


# Route: /request-activities
# Methods: GET, POST
# Purpose: This route allows the retrieval of all existing activities.

@activity_api.route('/request-activities', methods=['GET', 'POST'])
def request_activities():
    # Get all activities
    activities = Activity.query.all()
     # Check if there are any activities
    if activities is None: 
        return {"message": "Error: No activities exist"}
    # Initialize an empty list to store activity dictionaries
    activities_list = []  
    # Loop through each activity
    for activity in activities:  
        # Create a dictionary with the activity's id and name
        activity_dict = {'id': activity.id, 'name': activity.name}
         # Append the activity dictionary to the activities list
        activities_list.append(activity_dict)
    # Return the list of activities as a JSON response 
    return {'activities': activities_list}