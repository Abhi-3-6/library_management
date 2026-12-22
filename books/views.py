from django.views.generic import TemplateView
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)

from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    UserPassesTestMixin,
)

from django.urls import reverse_lazy
from django.db.models import Q

from .models import Book, Category
from .forms import BookForm
from rentals.models import Rental
from django.db.models import Sum
from django.utils import timezone
from django.contrib import messages
from django.db.models.deletion import ProtectedError
from django.shortcuts import redirect



class DashboardView(TemplateView):
    template_name = 'dashboard/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Check whether the user is logged in
        if self.request.user.is_authenticated:
            user_rentals = Rental.objects.filter(
                user=self.request.user
            )
        else:
            user_rentals = Rental.objects.none()

        active_rentals = user_rentals.filter(
            status='active'
        ).select_related('book')

        # Book statistics
        context['total_books'] = Book.objects.count()

        context['available_books'] = Book.objects.filter(
            available_copies__gt=0
        ).count()

        context['total_copies'] = (
            Book.objects.aggregate(total=Sum('total_copies'))['total'] or 0
        )

        context['available_copies'] = (
            Book.objects.aggregate(total=Sum('available_copies'))['total'] or 0
        )

        # User rental statistics
        context['active_rentals'] = active_rentals
        context['active_rental_count'] = active_rentals.count()

        context['returned_rental_count'] = user_rentals.filter(
            status='returned'
        ).count()

        context['overdue_rental_count'] = active_rentals.filter(
            due_date__lt=timezone.now()
        ).count()

        # Recent rental activity
        if self.request.user.is_staff:
            recent_rentals = Rental.objects.all()
        else:
            recent_rentals = user_rentals

        context['recent_rentals'] = recent_rentals.select_related(
            'book', 'user'
        ).order_by('-rented_at')[:5]

        return context



# 1. Display all books
class BookListView(ListView):

    model = Book
    template_name = 'books/book_list.html'
    context_object_name = 'books'
    paginate_by = 8

    def get_queryset(self):

        queryset = Book.objects.select_related(
            'category'
        ).order_by('title')

        search = self.request.GET.get('q')

        category = self.request.GET.get('category')

        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(author__icontains=search) |
                Q(isbn__icontains=search)
            )

        if category:
            queryset = queryset.filter(
                category_id=category
            )

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['categories'] = Category.objects.all()

        return context


# 2. Display individual book
class BookDetailView(DetailView):

    model = Book
    template_name = 'books/book_detail.html'
    context_object_name = 'book'


# Admin permission mixin
class AdminRequiredMixin(
    LoginRequiredMixin,
    UserPassesTestMixin
):

    def test_func(self):
        return self.request.user.is_staff


# 3. Add book
class BookCreateView(AdminRequiredMixin, CreateView):

    model = Book
    form_class = BookForm
    template_name = 'books/book_form.html'
    success_url = reverse_lazy('book_list')


# 4. Update book
class BookUpdateView(AdminRequiredMixin, UpdateView):

    model = Book
    form_class = BookForm
    template_name = 'books/book_form.html'
    success_url = reverse_lazy('book_list')


# 5. Delete book

class BookDeleteView(AdminRequiredMixin, DeleteView):

    model = Book
    template_name = 'books/book_confirm_delete.html'
    success_url = reverse_lazy('book_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        try:
            return super().post(request, *args, **kwargs)

        except ProtectedError:
            messages.error(
                request,
                f"'{self.object.title}' cannot be deleted because "
                "rental records are associated with this book."
            )

            return redirect('book_list')

