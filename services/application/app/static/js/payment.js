const btn = document.querySelector('#buy-membership');
const cancel_btn = document.querySelector('#cancel-membership');
const onetime_btn = document.querySelector('#checkout');

if (btn) {
    btn.addEventListener('click', event => {
        fetch('/stripe-checkout')
        .then((result) => {return result.json();})
        .then((data) => {
            const stripe = Stripe(data.checkout_public_key);
            stripe.redirectToCheckout({
                sessionId: data.checkout_session_id
            }).then(function(result) {
                console.log(result.error.message);
            });
        });
    });
}

if (cancel_btn) {
    cancel_btn.addEventListener('click', event => {
        fetch('/cancel-membership')
        .then((result) => {return result.json();})
        .then((data) => {
            console.log(data);
        });
    });
}

if (onetime_btn) {
    onetime_btn.addEventListener('click', event => {
        fetch('/stripe-booking-checkout')
        .then((result) => {return result.json();})
        .then((data) => {
            const stripe = Stripe(data.checkout_public_key);
            stripe.redirectToCheckout({
                sessionId: data.checkout_session_id
            }).then(function(result) {
                console.log(result.error.message);
            });
        });
    });
}
