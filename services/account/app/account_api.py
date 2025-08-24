# ///////////////////////////////////////////////////////////////////////////
# @file: routes.py
# @time-created: 2023/02/20
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
from flask import (request, 
                   Blueprint,
                   session,
                   url_for,
                   redirect,
                   g)
from app import db
from app.models import *
# ///////////////////////////////////////////////////////////////////////////


account_api = Blueprint('account_api', __name__)


@account_api.route('/test', methods=['GET'])
def test_api():
    # this is just a test
    return {'name': 'jackie'}


@account_api.route('/create-user', methods=['POST'])
def create_user():
    # get the data from the request
    data = request.get_json()
    # create a user object
    user = User(name=data['name'],
                email=data['email'],
                phone=data['phone'],
                password=data['password'],
                isMember=data['isMember'],
                isEmployee=data['isEmployee'])
    # add the user to the database
    user.add_user()
    # return a response
    return {'message': 'success'}


@account_api.route('/verify-user', methods=['POST'])
def verify_user():
    # get the data from the request
    data = request.get_json()
    # get the user from the database
    user = User.query.filter_by(email=data['email']).first()
    if user is None:
        return {'user': None, 'message': 'Invalid email :('}
    if user.verify_password(data['password']):
        # return user as json
        user_dict = {
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'phone': user.phone,
            'isMember': user.isMember,
            'isEmployee': user.isEmployee
        }
        return {'user': user_dict, 'message': None}
    return {'user': None, 'message': 'Wrong password :('}


@account_api.route('/request-by-email', methods=['POST'])
def request_user_by_email():
    email = request.get_json()['email']
    # get the user from the session
    user = User.query.filter_by(email=email).first()
    if user is None:
        return {'user': None}
    # return user as json
    user_dict = {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'phone': user.phone,
        'isMember': user.isMember,
        'isEmployee': user.isEmployee
    }
    return {'user': user_dict}


@account_api.route('/request-by-id', methods=['POST'])
def request_user_by_id():
    id = request.get_json()['id']
    # get the user from the session
    user = User.query.filter_by(id=id).first()
    if user is None:
        return {'user': None}
    # return user as json
    user_dict = {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'phone': user.phone,
        'isMember': user.isMember,
        'isEmployee': user.isEmployee
    }
    return {'user': user_dict}


@account_api.route('/request-by-phone', methods=['POST'])
def request_user_by_phone():
    phone = request.get_json()['phone']
    # get the user from the session
    user = User.query.filter_by(phone=phone).first()
    if user is None:
        return {'user': None}
    # return user as json
    user_dict = {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'phone': user.phone,
        'isMember': user.isMember,
        'isEmployee': user.isEmployee
    }
    return {'user': user_dict}


@account_api.route('/update-user', methods=['POST'])
def update_user():
    data = request.get_json()
    # get the user data from the session
    user = User.query.filter_by(id=data['id']).first()
    # check whether the info passed from the form 
    # is different from what is stored in the database
    # Update info if so
    if user.name != data['name']:
        name = data['name']
    else:
        name = user.name
    if user.phone != data['phone']:
        phone = data['phone']
    else:
        phone = user.phone
    if user.email != data['email']:
        email = data['email']
    else:
        email = user.email

    # update the user's information
    user.update_user(name,
                     phone,
                     email)

    # retreieve the updated user object
    user = User.query.filter_by(id=data['id']).first()
    
    # create a dictionary of the user's updated information
    user_dict = {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'phone': user.phone,
        'isMember': user.isMember,
        'isEmployee': user.isEmployee
    }
    # return the updated info
    return {'user': user_dict}


@account_api.route('/activate-membership', methods=['POST'])
def activate_membership():
    data = request.get_json()
    # get the user data from the session
    user = User.query.filter_by(id=data['id']).first()
    # set the member attribute to true
    user.isMember = True
    # commit to the session
    db.session.commit()
    # create a dictionary of the updated information
    user_dict = {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'phone': user.phone,
        'isMember': user.isMember,
        'isEmployee': user.isEmployee
    }
    # return the updated info
    return {'message': 'success', 'user': user_dict}


@account_api.route('/cancel-membership', methods=['POST'])
def cancel_membership():
    data = request.get_json()
    # get the user data from the session
    user = User.query.filter_by(id=data['id']).first()
    # set the member attribute to false
    user.isMember = False
    # commit to the session
    db.session.commit()
    # created dictionary of updated information
    user_dict = {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'phone': user.phone,
        'isMember': user.isMember,
        'isEmployee': user.isEmployee
    }
    # return the updated info
    return {'message': 'success', 'user': user_dict}


@account_api.route('/verify-admin', methods=['POST'])
def verify_admin():
    # get the data from the request
    data = request.get_json()
    # get the user from the database
    admin = Admin.query.filter_by(email=data['email']).first()
    if admin is None:
        return {'admin': None, 'message': 'Invalid email :('}
    if admin.verify_password(data['password']):
        # return user as json
        admin_dict = {
            'id': admin.id,
            'name': admin.name,
            'email': admin.email
        }
        return {'admin': admin_dict, 'message': None}
    return {'admin': None, 'message': 'Wrong password :('}


@account_api.route('/request-admin-by-email', methods=['POST'])
def request_admin_by_email():
    email = request.get_json()['email']
    # get the user from the session
    admin = Admin.query.filter_by(email=email).first()
    if admin is None:
        return {'admin': None}
    # return user as json
    admin_dict = {
        'id': admin.id,
        'name': admin.name,
        'email': admin.email
    }
    return {'admin': admin_dict}


@account_api.route('/request-users', methods=['GET', 'POST'])
def request_users():
    # query all of the users in the User table
    users = User.query.all()
    # declare a list to hold the users
    userList = []
    for user in users:
        # create a dictionary of info for the current user
        user_dict = {
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'phone': user.phone,
            'isMember': user.isMember,
            'isEmployee': user.isEmployee
        }
        # append it to the list
        userList.append(user_dict)
    # return the full user list
    return {'users': userList}


@account_api.route('/request-user-count', methods=['POST'])
def request_user_count():
    # count the number of users in the User table
    count = db.session.query(User).count()
    # return the count
    return {'count': count}


@account_api.route('/delete-user-request', methods=['POST'])
def delete_user():
    id = request.get_json()['id']
    # get the user data from the session
    user = User.query.filter_by(id=id).first()
    # check that the user actually exists and can be deleted
    if user is None:
        return {'message': 'User does not exist'}
    # if the user exists, delete them
    user.delete_user()
    # return a success message
    return {'message': 'success'}
