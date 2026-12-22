from django.contrib.auth.mixins import LoginRequiredMixin,UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.utils import timezone
from django.views.generic import ListView, View, TemplateView
from datetime import timedelta

from books.models import Book
from .models import Rental
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.decorators import method_decorator
from django.db.models import Sum
from .services import update_fine_payment
from django.views import View
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone

from .models import Rental, FinePayment
from .services import update_fine_payment
from django.db.models import Sum


class RentBookView(LoginRequiredMixin, View):

    def post(self, request, pk):

        with transaction.atomic():

            # Find and lock the selected book
            book = get_object_or_404(
                Book.objects.select_for_update(),
                pk=pk
            )

            # Check available copies
            if book.available_copies <= 0:
                messages.error(request, "Sorry, this book is not available.")
                return redirect('book_detail', pk=book.pk)

            # Check whether the user already has this book
            # as an active rental
            already_rented = Rental.objects.filter(
                user=request.user,
                book=book,
                status='active'
            ).exists()

            if already_rented:
                messages.warning(
                    request,
                    "You already have an active rental for this book."
                )
                return redirect('book_detail', pk=book.pk)

            # Calculate the rental period
            rented_at = timezone.now()
            due_date = rented_at + timedelta(days=7)

            # Create the rental record
            Rental.objects.create(
                user=request.user,
                book=book,
                rented_at=rented_at,
                due_date=due_date,
                status='active'
            )

            # Reduce available copies
            book.available_copies -= 1
            book.save(update_fields=['available_copies'])

        messages.success(
            request,
            f"You successfully rented '{book.title}' for 7 days!"
        )

        return redirect('book_detail', pk=book.pk)
class MyRentalsView(LoginRequiredMixin, ListView):
    model = Rental
    template_name = 'rentals/my_rentals.html'
    context_object_name = 'rentals'

    def get_queryset(self):

        rentals = Rental.objects.filter(
            user=self.request.user
        ).select_related('book').order_by('-rented_at')

        for rental in rentals:
            if rental.fine_amount > 0:
                update_fine_payment(rental)

        return rentals



class ReturnRentalView(LoginRequiredMixin, View):

    def post(self, request, pk):

        with transaction.atomic():

            # First, get the book ID associated with this rental.
            rental_info = get_object_or_404(
                Rental.objects.only('book_id'),
                pk=pk
            )

            # Lock the book first, matching the rental operation.
            book = get_object_or_404(
                Book.objects.select_for_update(),
                pk=rental_info.book_id
            )

            # Now lock the rental record.
            rental = get_object_or_404(
                Rental.objects.select_for_update(),
                pk=pk
            )

            # Check permission.
            if (
                rental.user_id != request.user.id
                and not request.user.is_staff
            ):
                raise PermissionDenied

            # Prevent duplicate returns.
            if rental.status == 'returned':
                messages.warning(
                    request,
                    "This book has already been returned."
                )
                return redirect('my_rentals')

            # Mark rental as returned.
            rental.status = 'returned'
            rental.returned_at = timezone.now()

            rental.save(
                update_fields=['status', 'returned_at']
            )

            # Restore one available copy without exceeding total stock.
            if book.available_copies < book.total_copies:
                book.available_copies += 1
                book.save(update_fields=['available_copies'])

        messages.success(
            request,
            f"You successfully returned '{book.title}'."
        )

        return redirect('my_rentals')
    
class RentalHistoryView(LoginRequiredMixin, ListView):
    model = Rental
    template_name = 'rentals/rental_history.html'
    context_object_name = 'history'

    def get_queryset(self):

        rentals = Rental.objects.filter(
            user=self.request.user,
            status='returned'
        ).select_related('book').order_by('-returned_at')

        for rental in rentals:
            if rental.fine_amount > 0:
                update_fine_payment(rental)

        return rentals


class AdminOverdueDashboardView(
    LoginRequiredMixin,
    UserPassesTestMixin,
    TemplateView
):
    template_name = 'rentals/admin_overdue.html'

    def test_func(self):
        return self.request.user.is_staff

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        now = timezone.now()

        active_rentals = Rental.objects.filter(
            status='active'
        ).select_related('user', 'book')

        overdue_rentals = active_rentals.filter(
            due_date__lt=now
        ).order_by('due_date')

        context['total_active_rentals'] = active_rentals.count()

        context['total_overdue_rentals'] = overdue_rentals.count()

        context['total_outstanding_fines'] = sum(
            rental.fine_amount for rental in overdue_rentals
        )

        context['overdue_rentals'] = overdue_rentals

        return context


class AdminFinePaymentView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = FinePayment
    template_name = 'rentals/admin_fines.html'
    context_object_name = 'payments'

    def test_func(self):
        return self.request.user.is_staff

    def get_queryset(self):
        rentals = Rental.objects.select_related('user', 'book')

        for rental in rentals:
            if rental.fine_amount > 0:
                update_fine_payment(rental)

        return FinePayment.objects.select_related(
            'rental__user',
            'rental__book'
        ).order_by('status', '-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        payments = context['payments']

        pending = payments.filter(status='pending')
        paid = payments.filter(status='paid')

        context['total_payments'] = payments.count()
        context['pending_count'] = pending.count()
        context['paid_count'] = paid.count()

        context['pending_amount'] = (
            pending.aggregate(total=Sum('amount'))['total'] or 0
        )

        context['paid_amount'] = (
            paid.aggregate(total=Sum('amount'))['total'] or 0
        )

        return context



class MarkFinePaidView(LoginRequiredMixin, UserPassesTestMixin, View):

    def test_func(self):
        return self.request.user.is_staff

    def post(self, request, pk):
        payment = get_object_or_404(FinePayment, pk=pk)

        if payment.status == 'pending':
            payment.status = 'paid'
            payment.paid_at = timezone.now()
            payment.save(update_fields=['status', 'paid_at'])

            messages.success(request, 'Fine payment marked as paid.')

        else:
            messages.info(request, 'This fine has already been paid.')

        return redirect('admin_fines')