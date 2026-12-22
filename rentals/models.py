
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import math


FINE_PER_DAY = 10


def calculate_due_date():
    return timezone.now() + timedelta(days=7)


class Rental(models.Model):

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('returned', 'Returned'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='rentals'
    )

    book = models.ForeignKey(
        'books.Book',
        on_delete=models.PROTECT,
        related_name='rentals'
    )

    rented_at = models.DateTimeField(auto_now_add=True)

    due_date = models.DateTimeField(
        default=calculate_due_date
    )

    returned_at = models.DateTimeField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active'
    )

    def is_overdue(self):
        return (
            self.status == 'active'
            and timezone.now() > self.due_date
        )

    def time_remaining(self):
        if self.status == 'returned':
            return timedelta(0)

        return self.due_date - timezone.now()

    @property
    def overdue_days(self):
        end_time = (
            self.returned_at
            if self.status == 'returned' and self.returned_at
            else timezone.now()
        )

        if end_time <= self.due_date:
            return 0

        overdue_time = end_time - self.due_date

        return math.ceil(
            overdue_time.total_seconds() / 86400
        )

    @property
    def fine_amount(self):
        return self.overdue_days * FINE_PER_DAY

    def __str__(self):
        return f"{self.user.username} - {self.book.title}"

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'book'],
                condition=models.Q(status='active'),
                name='unique_active_user_book_rental'
            )
        ]

class FinePayment(models.Model):

    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
    ]

    rental = models.OneToOneField(
        Rental,
        on_delete=models.PROTECT,
        related_name='fine_payment'
    )

    amount = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='pending'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    paid_at = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.rental.user.username} - ₹{self.amount} - {self.status}"