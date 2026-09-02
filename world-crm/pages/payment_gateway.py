"""
Payment gateway integration stub.

In production, replace the body of `charge()` with a real call to
Stripe or PayPal, e.g.:

    import stripe
    stripe.api_key = settings.STRIPE_SECRET_KEY
    intent = stripe.PaymentIntent.create(
        amount=int(amount * 100),
        currency=currency.lower(),
        payment_method_data={"type": "card", "card": {...}},
        confirm=True,
    )
    return {
        "payment_id": intent.id,
        "transaction_id": intent.latest_charge,
        "status": intent.status,
        "last4": intent.charges.data[0].payment_method_details.card.last4,
    }

IMPORTANT: raw card numbers / CVVs must NEVER be written to the database.
This function only ever returns the non-sensitive fields defined in the
PAYMENTS table (payment_id, transaction_id, status, last4). The caller
(views.py) is responsible for discarding the raw card data immediately
after this call returns.
"""
import uuid


class PaymentDeclined(Exception):
    """Raised when the (simulated) gateway declines the charge."""


def charge(amount, currency, method, card_number=None, cvv=None, upi_id=None, bank=None):
    payment_id = "pay_" + uuid.uuid4().hex[:16]
    transaction_id = "txn_" + uuid.uuid4().hex[:16]

    last4 = None
    if method == "card":
        digits = "".join(ch for ch in (card_number or "") if ch.isdigit())
        if len(digits) < 12:
            raise PaymentDeclined("Card number looks invalid.")
        last4 = digits[-4:]

    # Simulated success response — only non-sensitive data returned.
    return {
        "payment_id": payment_id,
        "transaction_id": transaction_id,
        "status": "succeeded",
        "last4": last4,
    }
