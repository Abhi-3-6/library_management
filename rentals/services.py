
from .models import Rental, FinePayment


def update_fine_payment(rental):

    fine_amount = rental.fine_amount

    # No fine is due.
    if fine_amount <= 0:
        return None

    payment, created = FinePayment.objects.get_or_create(
        rental=rental,
        defaults={
            'amount': fine_amount,
            'status': 'pending',
        }
    )

    # Update only pending payments.
    if not created and payment.status == 'pending':
        if payment.amount != fine_amount:
            payment.amount = fine_amount
            payment.save(update_fields=['amount'])

    return payment

