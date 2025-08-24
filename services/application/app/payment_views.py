# ///////////////////////////////////////////////////////////////////////////
# @file: payment_views.py
# @time-created: 2023/03/28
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
from app import app
import stripe
import requests
import datetime
# ///////////////////////////////////////////////////////////////////////////


payment_views = Blueprint('payment_views', __name__)


stripe.api_key = app.config['STRIPE_SECRET_KEY']


@payment_views.route('/stripe-checkout', methods=['GET'])
def stripe_checkout():
    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[{
            'price': 'price_1Mr39TC1NwP1lP0CAVivFj28',
            'quantity': 1,
        }],
        mode='subscription',
        success_url=url_for('payment_views.stripe_checkout_success', _external=True)\
            +'?session_id={CHECKOUT_SESSION_ID}',
        cancel_url=request.referrer,
    )
    return {
        'checkout_session_id': session['id'], 
        'checkout_public_key': app.config['STRIPE_PUBLIC_KEY']
    }


@payment_views.route('/stripe-checkout-success', methods=['GET'])
def stripe_checkout_success():
    if 'current-user' in session:
        res = requests.post(
            "http://account:9001/activate-membership",
            json={'id': session['current-user']['id']}
        )
    else:
        res = requests.post(
            "http://account:9001/activate-membership",
            json={'id': session['user']['id']}
        )
    if res.status_code == 200:
        return render_template('ui_snippets/checkout-success.html')
    return {'error': 'Something went wrong'}


@payment_views.route('/cancel-membership', methods=['GET'])
def cancel_membership():
    # sub_id = 
    # subscription = stripe.Subscription.retrieve(
    res = requests.post(
        "http://account:9001/cancel-membership",
        json={'id': session['user']['id']}
    )
    if res.status_code == 200:
        return render_template('ui_snippets/cancel-membership.html')
    return {'error': 'Something went wrong'}


@payment_views.route('/stripe-booking-checkout', methods=['GET'])
def stripe_booking_checkout():
    # one time payment for non-members here
    items = []
    if 'cart' not in session:
        return {'error': 'No items in cart'}
    cart = session['cart']
    basket = requests.post(
        "http://booking:9002/show_shopping_basket",
        json={'booking_slot_ids': cart}
    )
    if basket.status_code != 200:
        return "Something went wrong"
    basket = basket.json()['basket']
    for item in basket:
        items.append({
            'price': item['price_id'],
            'quantity': 1,
        })
    if check_discount(basket):
        discount_amount = requests.get(
            "http://booking:9002/request-misc-pricing"
        ).json()['discount']
        coupon = stripe.Coupon.create(
            percent_off=int(discount_amount),
            duration='once',
        )
        stripe_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=items,
            mode='payment',
            discounts=[{
                'coupon': coupon.id,
            }],
            success_url=url_for('payment_views.stripe_booking_checkout_success', 
                                _external=True) +'?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=request.referrer,
        )
    else:
        stripe_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=items,
            mode='payment',
            success_url=url_for('payment_views.stripe_booking_checkout_success', 
                                _external=True) +'?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=request.referrer,
        )
    return {
        'checkout_session_id': stripe_session['id'], 
        'checkout_public_key': app.config['STRIPE_PUBLIC_KEY']
    }


def check_discount(basket) -> bool:
    date = []
    for item in basket:
        date.append(datetime.datetime.strptime(str(item["date"]), "%a %d %b"))
    date.sort()
    # check if there are more than 3 bookings in a week period
    # if so, apply discount
    discount = False
    if len(date) > 3:
        delta = date[2] - date[0]
        if delta.days <= 7:
            discount = True
    return discount


@payment_views.route('/stripe-booking-checkout-success', methods=['GET'])
def stripe_booking_checkout_success():
    cart = session['cart']
    res = requests.post(
        "http://booking:9002/create-booking",
        json={
            'user_id': session['user']['id'],
            'booking_slot_ids': cart
        })
    if res.status_code != 200:
        return "Something went wrong"
    res = res.json()
    session.pop('cart', None)
    return render_template('ui_snippets/checkout-success.html')
