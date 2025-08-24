# ///////////////////////////////////////////////////////////////////////////
# @file: app_views.py
# @time-created: 2023/02/20
# ///////////////////////////////////////////////////////////////////////////

# ///////////////////////////////////////////////////////////////////////////
# imports
from flask import (render_template,
                   Blueprint,
                   g,
                   session,
                   request,
                   redirect,
                   url_for)
from app.forms import (LoginForm, 
                       SignUpForm, 
                       AccountForm)
from app.payment_views import check_discount
import requests
import datetime
# ///////////////////////////////////////////////////////////////////////////


app_views = Blueprint('app_views', __name__)


@app_views.before_request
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
            json={'email':session['admin']['email']}
        )
        if res.status_code == 200:
            res = res.json()
            g.user = res['admin']


@app_views.route('/')
def index():
    """Home page of the website"""
    return render_template('site/index.html')


@app_views.route('/user-info')
def user_info():
    # get a response from the account service using http get
    res = requests.get(
        url_for('account_api.get_user_info')
    ).json()
    return "Your account name is: " + res['account_name']


@app_views.route('/dashboard', methods=['GET'])
def dashboard():
    # if there is no user in the session
    # redirect to the login page
    if not g.user:
        return redirect(url_for('app_views.login'))
    # if there is no admin in the session, get the user's
    # upcoming bookings to display on the dashboard
    if 'admin' not in session:
        bookings = requests.post(
            "http://booking:9002/request-bookings",
            json={'user_id': g.user['id']}
        )
        if bookings.status_code != 200:
            return "Something went wrong"
        bookings = bookings.json()
        data = {'data': []}
    # otherwise, if an admin is logged in
    # get usage and sales data to display
    else:
        bookings = {"bookings": []}
        data = requests.get("http://booking:9002/usage-graph")
        if data.status_code != 200:
            return "Something went wrong"
        data = data.json()
    return render_template('site/dashboard.html', 
                           bookings=bookings["bookings"],
                           data=data)


@app_views.route('/dashboard/remove-booking/<booking_id>', methods=['GET'])
def remove_booking(booking_id):
    if not g.user:
        return redirect(url_for('app_views.login'))
    res = requests.post(
        "http://booking:9002/remove-booking",
        json={
            'id': booking_id
        }
    )
    if res.status_code != 200:
        return "Something went wrong"
    if "message" in res.json():
        return redirect(request.referrer)
    return redirect(request.referrer)


@app_views.route('/calendar/<fac_id>/<time_index>', methods=['GET'])
def calendar(fac_id, time_index):
    if not g.user:
        return redirect(url_for('app_views.login'))
    facilities = requests.get(
        "http://booking:9002/request-facilities"
    ).json()["facilities"]
    start_of_week = datetime.datetime.now() - \
        datetime.timedelta(days=datetime.datetime.now().weekday())
    date = start_of_week + datetime.timedelta(days=7) * int(time_index)
    date_array = []
    for i in range(7):
        today = date + datetime.timedelta(days=i)
        date_array.append(today.date().strftime('%a %d %b'))
    table = requests.post("http://booking:9002/show-booking-availability",
                        json={
                            'user_id': g.user['id'],
                            'facility_id': fac_id,
                            'date': date.date().isoformat()
                        })
    if table.status_code != 200:
        return "Something went wrong"
    table = table.json()
    discount = False
    discount_amount = requests.get(
            "http://booking:9002/request-misc-pricing"
        ).json()['discount']
    if 'cart' in session:
        cart = session['cart']
        basket = requests.post("http://booking:9002/show_shopping_basket",
                            json={
                                'booking_slot_ids': cart,
                            })
        if basket.status_code != 200:
            return "Something went wrong"
        basket = basket.json()
        discount = check_discount(basket["basket"])
    else:
        basket = {"basket": []}
    total = sum(slot["price"] for slot in basket["basket"])
    dis_total = total * (100 - discount_amount) / 100 if discount else total
    print(total, dis_total, flush=True)
    return render_template('site/calendar.html',
                           facilities=facilities,
                           booking_slots=table["table"],
                           dates=date_array,
                           basket=basket["basket"],
                           total=total,
                           discount=dis_total)


@app_views.route('/calendar/add-to-cart/<slot_id>', methods=['GET'])
def add_to_cart(slot_id):
    if not g.user:
        return redirect(url_for('app_views.login'))
    if 'cart' not in session:
        session['cart'] = []
    cart = session['cart']
    if slot_id in cart:
        cart.remove(slot_id)
    else:
        cart.append(slot_id)
    session['cart'] = cart
    return redirect(request.referrer)


@app_views.route('/calendar/clear-cart', methods=['GET'])
def clear_cart():
    if not g.user:
        return redirect(url_for('app_views.login'))
    session.pop('cart', None)
    return redirect(request.referrer)


@app_views.route('/calendar/checkout', methods=['GET'])
def checkout():
    if not g.user:
        return redirect(url_for('app_views.login'))
    if 'cart' not in session:
        return redirect(url_for('app_views.calendar'))
    cart = session['cart']
    if len(cart) == 0:
        return redirect(url_for('app_views.calendar'))
    # if g.user['isMember']:
    session.pop('cart', None)
    res = requests.post("http://booking:9002/create-booking",
                        json={
                            'user_id': g.user['id'],
                            'booking_slot_ids': cart
                        })
    if res.status_code != 200:
        return "Something went wrong"
    res = res.json()
    return render_template('ui_snippets/checkout-success.html')
    # else:
    #     return redirect(url_for('payment_views.stripe_booking_checkout'))

@app_views.route('/calendar/book-customer', methods=['POST'])
def book_customer():
    if not g.user:
        return redirect(url_for('app_views.login'))
    if 'cart' not in session:
        return redirect(url_for('app_views.calendar'))
    cart = session['cart']
    if len(cart) == 0:
        return redirect(url_for('app_views.calendar'))
    session.pop('cart', None)
    if request.method == 'POST':
        email = request.form['customer-email']
        res = requests.post(
            "http://account:9001/request-by-email",
            json={'email': email}
        )
        customer = res.json()['user']['id']
    res = requests.post("http://booking:9002/create-booking",
                        json={
                            'user_id': customer,
                            'booking_slot_ids': cart
                        })
    if res.status_code != 200:
        return "Something went wrong"
    res = res.json()
    return render_template('ui_snippets/checkout-success.html')


@app_views.route('/favorite', methods=['GET'])
def favorite():
    if not g.user:
        return redirect(url_for('app_views.login'))
    return render_template('site/favorite.html')


@app_views.route('/account', methods=['GET', 'POST'])
def account():
    # if there is no user logged in,
    # return the user to the login page
    if not g.user:
        return redirect(url_for('app_views.login'))
    if 'current-user' in session:
        session.pop('current-user', None)
    form = AccountForm()
    # get the current logged in user's id
    id = session['user']['id']
    if form.validate_on_submit() and request.method == 'POST':
        # update the user's details
        res = requests.post(
            "http://account:9001/update-user",
            json={
                'id': id,
                'name': form.name.data,
                'phone': form.phone.data,
                'email': form.email.data
            }
        )
        session.pop('user', None)
        if res.status_code != 200:
            errors = {'Something went wrong'}
            return render_template('site/account.html', form=form, errors=errors)
    res = requests.post(
        "http://account:9001/request-by-id",
        json={
            'id': id
        }
    )
    res = res.json()
    session['user'] = res['user']
    errors = form.errors.values()
    return render_template('site/account.html', form=form, errors=errors)


@app_views.route('/edit-user-account', methods=['GET', 'POST'])
def edit_user_account():
    if not g.user:
        return redirect(url_for('app_views.login'))
    form = AccountForm()
    # get the id of the user selected by the employee/admin
    id = session['current-user']['id']
    if form.validate_on_submit() and request.method == 'POST':
        # update the user's details
        res = requests.post(
            "http://account:9001/update-user",
            json={
                'id': id,
                'name': form.name.data,
                'phone': form.phone.data,
                'email': form.email.data
            }
        )
        session.pop('current-user', None)
        if res.status_code != 200:
            errors = {'Something went wrong'}
            return render_template('site/edit-user-account.html', form=form, errors=errors)
    res = requests.post(
        "http://account:9001/request-by-id",
        json={
            'id': id
        }
    )
    res = res.json()
    session['current-user'] = res['user']
    errors = form.errors.values()
    return render_template('site/edit-user-account.html', form=form, errors=errors)


@app_views.route('/signup', methods=['GET', 'POST'])
def signup():
    form = SignUpForm()
    if form.validate_on_submit() and request.method == 'POST':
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
            return render_template('forms/signup.html', form=form, errors=errors)
        return redirect(url_for('app_views.login'))
    errors = form.errors.values()
    return render_template('forms/signup.html', form=form, errors=errors)


@app_views.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit() and request.method == 'POST':
        session.pop('user', None)
        session.pop('admin', None)
        email = form.email.data
        password = form.password.data
        res = requests.post(
            "http://account:9001/verify-user",
            json={
                'email': email,
                'password': password
            }
        )
        if res.status_code != 200:
            errors = {'Something went wrong :('}
            return render_template('forms/login.html', form=form, errors=errors)
        res = res.json()  # convert response to json
        if res['user'] is None:  # user not found
            errors = {res['message']}
            return render_template('forms/login.html', form=form, errors=errors)
        if res['message']:  # wrong password
            errors = {res['message']}
            return render_template('forms/login.html', form=form, errors=errors)
        session['user'] = res['user']
        return redirect(url_for('app_views.dashboard'))
    errors = form.errors.values()
    return render_template('forms/login.html', form=form, errors=errors)


@app_views.route('/logout', methods=['GET', 'POST'])
def logout():
    # removes any user that may be logged in to the session
    # redirects to the home page/landing page
    session.pop('user', None)
    session.pop('admin', None)
    session.pop('current-user', None)
    return redirect('/')


@app_views.route('/show-booking-availability', methods=['GET', 'POST', 'OPTIONS'])
def show_booking_availability():
    # Get the user's id from the session
    user_id = session['user']['id']
    data = request.get_json()
    if "facility_id" not in data:
        return {"message": "Error: No facility id provided"}
    if "date" not in data:
        return {"message": "Error: No date provided"}
    # Get booking data from the booking service
    res = requests.post("http://booking:9002/show-booking-availability",
                        json={
                            'user_id': user_id,
                            'facility_id': data['facility_id'],
                            'date': data['date']
                        })
    return res.json()


@app_views.route('/users', methods=['GET', 'POST'])
def users():
    # return to login page if no user is logged in 
    if not g.user:
        return redirect(url_for('app_views.login'))
    
    # request a list of all users
    res = requests.get("http://account:9001/request-users")
    if res.status_code != 200:
        return redirect('/dashboard')
    res = res.json()
    users = res['users']

    if request.method == 'POST':
        # if a booking option has been selected for a user
        if request.form.get('book'):
            # get the id of the user from the html element
            id = request.form.get('book')
            # retrieve the user's details
            res = requests.post(
                "http://account:9001/request-by-id",
                json={
                    'id': id
                }
            )
            res = res.json()
            # set the currently selected user to that user
            session['current-user'] = res['user']
            return redirect(url_for('app_views.book_for_user'))
        # if the edit button has been selected
        elif request.form.get('edit'):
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
    
    return render_template('site/users.html', users=users)


@app_views.route('/book-for-user', methods=['GET', 'POST'])
def book_for_user():
    if not g.user:
        return redirect(url_for('app_views.login'))
    # get the bookings of the selected user
    bookings = requests.post(
        "http://booking:9002/request-bookings",
        json={'user_id': session['current-user']['id']}
    )
    if bookings.status_code != 200:
        return "Something went wrong"
    bookings = bookings.json()

    return render_template('site/book-for-user.html', bookings=bookings['bookings'])
