# ///////////////////////////////////////////////////////////////////////////
# @file: admin_views.py
# @time-created: 2023/03/29
# ///////////////////////////////////////////////////////////////////////////
import datetime

# ///////////////////////////////////////////////////////////////////////////
# imports
from flask import (render_template,
                   Blueprint,
                   g,
                   session,
                   request,
                   redirect,
                   url_for)
from app.forms import (SignUpForm,
                       LoginForm,
                       FacilityForm,
                       EventForm)
import requests
from werkzeug.datastructures import CombinedMultiDict

# ///////////////////////////////////////////////////////////////////////////


admin_views = Blueprint('admin_views', __name__)


@admin_views.before_request
def before_request():
    """
    This will check for user info before each request 
    so that we can make sure the user is logged in
    """
    g.user = None
    if 'user' in session:
        res = requests.post(
            "http://account:9001/request-by-email",
            json={'email': session['user']['email']}
        )
        if res.status_code == 200:
            res = res.json()
            g.user = res['user']
    elif 'admin' in session:
        res = requests.post(
            "http://account:9001/request-admin-by-email",
            json={'email': session['admin']['email']}
        )
        if res.status_code == 200:
            res = res.json()
            g.user = res['admin']


@admin_views.route('/create-employee', methods=['GET', 'POST'])
def create_employee():
    form = SignUpForm()
    if form.validate_on_submit() and request.method == 'POST':
        res = requests.post(
            "http://account:9001/create-user",
            json={
                'name': form.name.data,
                'email': form.email.data,
                'phone': form.phone.data,
                'password': form.password.data,
                'isEmployee': True
            }
        )
        # employee = User(name=name, email=email, phone=phone, password=password, isEmployee=True)
        # employee.add_user()
        # redirect the admin back to the same add employee page, to add further employees if required
    # Add functionality to check that the current user is the admin - other users cannot access this page
    errors = form.errors.values()
    return render_template('#')  # reload the page to add an employee


@admin_views.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    # routes to login page specifically for admins
    form = LoginForm()
    if form.validate_on_submit() and request.method == 'POST':
        # first logs any user that may already be logged in out of the session
        session.pop('user', None)
        session.pop('admin', None)
        email = form.email.data
        password = form.password.data
        # request to the account service to verify the admin login details
        res = requests.post(
            "http://account:9001/verify-admin",
            json={
                'email': email,
                'password': password
            }
        )
        # check that the request was successful
        if res.status_code != 200:
            errors = {'Something went wrong :('}
            return render_template('forms/admin_login.html', form=form, errors=errors)
        res = res.json()  # convert response to json
        if res['admin'] is None:  # admin not found
            errors = {res['message']}
            return render_template('forms/admin_login.html', form=form, errors=errors)
        if res['message']:  # wrong password
            errors = {res['message']}
            return render_template('forms/admin_login.html', form=form, errors=errors)
        session['admin'] = res['admin']
        return redirect(url_for('app_views.dashboard'))
    errors = form.errors.values()
    return render_template('forms/admin_login.html', form=form, errors=errors)


@admin_views.route('/admin-users', methods=['GET', 'POST'])
def admin_users():
    # method routes admin to a page to handle users

    # if the admin is not logged in already, redirect to the admin login page
    if not g.user:
        return redirect(url_for('app_views.admin_login'))

    # request a list of all users from account service
    res = requests.get("http://account:9001/request-users")
    if res.status_code != 200:
        return redirect('/dashboard')
    res = res.json()
    users = res['users']

    form = SignUpForm()
    if request.method == 'POST':
        # create a user
        if form.validate_on_submit():
            # make a request to the account service to create a new user
            res = requests.post(
                "http://account:9001/create-user",
                json={
                    'name': form.name.data,
                    'email': form.email.data,
                    'phone': form.phone.data,
                    'password': form.password.data,
                    'isMember': False,
                    'isEmployee': False
                }
            )
            if res.status_code != 200:
                errors = {'Something went wrong :('}
                return redirect(url_for('admin_views.admin_users'))
            return redirect(url_for('admin_views.admin_users'))
        # delete a user
        elif request.form.get('delete'):
            id = request.form.get('delete')
            res = requests.post(
                "http://account:9001/delete-user-request",
                json={
                    'id': id
                })
            return redirect(url_for('admin_views.admin_users'))
        # check a user's bookings
        elif request.form.get('book'):
            id = request.form.get('book')
            res = requests.post(
                "http://account:9001/request-by-id",
                json={
                    'id': id
                }
            )
            res = res.json()
            session['current-user'] = res['user']
            return redirect(url_for('app_views.book_for_user'))
        # edit a user's info
        elif request.form.get('edit'):
            id = request.form.get('edit')
            res = requests.post(
                "http://account:9001/request-by-id",
                json={
                    'id': id
                }
            )
            res = res.json()
            session['current-user'] = res['user']
            return redirect(url_for('app_views.edit_user_account'))

    errors = form.errors.values()
    return render_template('site/users.html', users=users, userForm=form, errors=errors)


@admin_views.route('/admin-employees', methods=['GET', 'POST'])
def admin_employees():
    # method for admin to handle employee accounts

    # first check that the admin is actually logged in
    if not g.user:
        return redirect(url_for('app.views.login'))

    # request a list of all users from the account service
    res = requests.get("http://account:9001/request-users")
    if res.status_code != 200:
        return redirect('/dashboard')
    res = res.json()
    users = res['users']

    form = SignUpForm()
    if request.method == 'POST':
        if request.form.get('edit'):
            # get the user's id from the button
            id = request.form.get('edit')
            # get the user details
            res = requests.post(
                "http://account:9001/request-by-id",
                json={
                    'id': id
                }
            )
            res = res.json()
            session['current-user'] = res['user']
            return redirect(url_for('app_views.edit_user_account'))
        elif form.validate_on_submit():
            # make a request to the account service to create a new employee
            res = requests.post(
                "http://account:9001/create-user",
                json={
                    'name': form.name.data,
                    'email': form.email.data,
                    'phone': form.phone.data,
                    'password': form.password.data,
                    'isMember': True,
                    'isEmployee': True
                }
            )
            if res.status_code != 200:
                errors = {'Something went wrong :('}
                return redirect(url_for('admin_views.admin_employees'))
            return redirect(url_for('admin_views.admin_employees'))
        # delete an employee
        elif request.form.get('delete'):
            id = request.form.get('delete')
            res = requests.post(
                "http://account:9001/delete-user-request",
                json={
                    'id': id
                })
            return redirect(url_for('admin_views.admin_employees'))

    return render_template('site/employees.html', users=users, userForm=form)


@admin_views.route('/admin-facilities', methods=['GET', 'POST'])
def admin_facilities():
    # if the admin is not logged in, redirect to admin login page
    if not g.user:
        return redirect(url_for('app_views.admin_login'))
    facility_form = FacilityForm()
    errors = []
    if request.method == 'POST':
        # if the delete facility button has been pressed
        if request.form.get('delete-facility'):
            id = request.form.get('delete-facility')
            # request to remove the selected facility
            res = requests.post(
                "http://booking:9002/remove-facility",
                json={
                    'id': id
                })
            if res.status_code != 200:
                return {'message': 'Something went wrong :('}
            if res.json()['message'] != 'Success':
                return {'message': res.json()['message']}
        # if the delete event button has been pressed
        elif request.form.get('delete-event'):
            id = request.form.get('delete-event')
            # request to remove the selected event
            res = requests.post(
                "http://booking:9002/remove-event",
                json={
                    'id': id
                })
            if res.status_code != 200:
                return {'message': 'Something went wrong :('}
            if res.json()['message'] != 'Success':
                return {'message': res.json()['message']}
        else:
            # if neither of the previous two, the add facility option must have
            # been selected
            add_facility = request.form.get('AddFacility')
            if add_facility is not None:
                if facility_form.validate_on_submit() and request.method == 'POST':
                    general_use = request.form.get('general_use')
                    print(general_use, flush=True)
                    if general_use is not None:
                        general_use = True
                    else:
                        general_use = False
                    # request to create a facility with the details from the form
                    res = requests.post(
                        "http://booking:9002/create-facility",
                        json={
                            'name': facility_form.name_Facility.data,
                            'capacity': facility_form.capacity.data,
                            'opening_time': facility_form.opening_time.data.isoformat(),
                            'closing_time': facility_form.closing_time.data.isoformat(),
                            'session_duration': facility_form.session_duration.data,
                            'slot_duration': facility_form.slot_duration.data,
                            'general_use': general_use,
                        }
                    )
                errors = facility_form.errors.values()

            facility_id = request.form.get('AddEvent')
            if facility_id is not None:
                event_form = EventForm()
                event_form.name_Event.data = request.form.get(facility_id + "-Add-Event-Name")
                print(request.form.get(facility_id + "-Add-Event-Start=Time"), flush=True)
                event_form.start_time.data = datetime.datetime.strptime(request.form.get(facility_id + "-Add-Event-Start=Time"), '%H:%M').time()
                event_form.end_time.data = datetime.datetime.strptime(request.form.get(facility_id + "-Add-Event-End-Time"), '%H:%M').time()
                event_form.day.data = request.form.get(facility_id + "-Add-Event-Day")
                event_form.facility_id.data = facility_id

                if event_form.validate_on_submit():
                    bookable = request.form.get(facility_id + "-Add-Event-End-Bookable")
                    if bookable is not None:
                        bookable = True
                    else:
                        bookable = False
                    res = requests.post(
                        "http://booking:9002/create-event",
                        json={
                            'name': event_form.name_Event.data,
                            'start_time': event_form.start_time.data.isoformat(),
                            'end_time': event_form.end_time.data.isoformat(),
                            'bookable': bookable,
                            'day': event_form.day.data,
                            'facility_id': facility_id,
                        }
                    )
                errors = event_form.errors.values()
    facilities = requests.get(
        "http://booking:9002/request-facilities"
    ).json()["facilities"]
    return render_template('site/facilities.html', facilityForm=facility_form,
                           facilities=facilities, errors=errors)


@admin_views.route('/admin-pricing', methods=['GET', 'POST'])
def admin_pricing():
    if not g.user:
        return redirect(url_for('app_views.admin_login'))
    pricing = requests.get("http://booking:9002/request-facility-pricing")
    if pricing.status_code != 200:
        return {'message': 'Something went wrong :('}
    pricing = pricing.json()
    if request.method == 'POST':
        for c in pricing['cost']:
            facility_id = c['facility_id']
            cost = request.form.get(str(facility_id) + '-price')
            try:
                cost = float(cost)
                if cost > 0:
                    c['cost'] = float(request.form.get(str(facility_id) + '-price'))
            except ValueError:
                pass
            if request.form.get(str(facility_id) + '-id') is not None:
                c['stripe_price_id'] = request.form.get(str(facility_id) + '-id')
        pricing = requests.post("http://booking:9002/update-facility-pricing",
                                json={'cost': pricing['cost']})
        if pricing.status_code != 200:
            return {'message': 'Something went wrong :('}
        pricing = pricing.json()

    misc = requests.get("http://booking:9002/request-misc-pricing")
    if misc.status_code != 200:
        return {'message': 'Something went wrong :('}
    misc = misc.json()

    if request.method == 'POST':
        misc['monthly_membership'] = float(request.form.get('monthly_membership'))
        misc['annual_membership'] = float(request.form.get('annual_membership'))
        misc['discount'] = float(request.form.get('discount'))

        requests.post("http://booking:9002/update-misc-pricing", json={'monthly_membership': misc['monthly_membership'],
                                                                       'annual_membership': misc['annual_membership'],
                                                                       'discount': misc['discount']
                                                                       })

    return render_template('site/pricing.html', cost=pricing['cost'], misc=misc)
