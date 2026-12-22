
from django.urls import path

from .views import (
    RentBookView,
    MyRentalsView,
    ReturnRentalView,
    RentalHistoryView,
    AdminOverdueDashboardView,
    AdminFinePaymentView,
    MarkFinePaidView,
)

urlpatterns = [
    path('rent/<int:pk>/', RentBookView.as_view(), name='rent_book'),

    path('my/', MyRentalsView.as_view(), name='my_rentals'),

    path(
        '<int:pk>/return/',
        ReturnRentalView.as_view(),
        name='return_rental'
    ),
    path('history/', RentalHistoryView.as_view(), name='rental_history'),
    path(
    'admin/overdue/',
    AdminOverdueDashboardView.as_view(),
    name='admin_overdue'
),
path(
    'admin/fines/',
    AdminFinePaymentView.as_view(),
    name='admin_fines'
),

path(
    'admin/fines/<int:pk>/paid/',
    MarkFinePaidView.as_view(),
    name='mark_fine_paid'
),
]
