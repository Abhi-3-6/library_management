
from django import forms
from .models import Book
from rentals.models import Rental


class BookForm(forms.ModelForm):

    class Meta:
        model = Book

        fields = [
            'title',
            'author',
            'isbn',
            'category',
            'description',
            'cover_image',
            'total_copies',
            'available_copies',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter book title'
            }),

            'author': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter author name'
            }),

            'isbn': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter ISBN'
            }),

            'category': forms.Select(attrs={
                'class': 'form-select'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter book description'
            }),

            'cover_image': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter book cover image URL'
            }),

            'total_copies': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1
            }),

            'available_copies': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        total = cleaned_data.get('total_copies')
        available = cleaned_data.get('available_copies')

        if total is not None and available is not None:

            if available > total:
                raise forms.ValidationError(
                    'Available copies cannot exceed total copies.'
                )

            # Check how many copies are currently rented.
            if self.instance and self.instance.pk:

                active_rentals = Rental.objects.filter(
                    book=self.instance,
                    status='active'
                ).count()

                if total < active_rentals:
                    raise forms.ValidationError(
                        f'You cannot set total copies to {total}. '
                        f'{active_rentals} copies are currently rented.'
                    )

                # Available copies cannot exceed copies not currently rented.
                max_available = total - active_rentals

                if available > max_available:
                    raise forms.ValidationError(
                        f'Only {max_available} copies can be available '
                        f'because {active_rentals} copies are currently rented.'
                    )

        return cleaned_data
