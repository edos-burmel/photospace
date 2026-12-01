from django import forms

from .models import Gallery


class GalleryForm(forms.ModelForm):
    class Meta:
        model = Gallery
        help_texts = {
            "is_public": "Публічна галерея відкривається за посиланням без входу в акаунт",
        }
        fields = [
            "title",
            "description",
            "event_date",
            "is_public",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "event_date": forms.DateInput(
                attrs={"type": "date", "class": "form-control"},
                format="%Y-%m-%d",
            ),
            "is_public": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
