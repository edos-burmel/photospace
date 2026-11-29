from django import forms

from .models import Gallery


class GalleryForm(forms.ModelForm):
    class Meta:
        model = Gallery
        fields = [
            "title",
            "description",
            "event_date",
            "is_public",
        ]
        widgets = {
            "event_date": forms.DateInput(
                attrs={"type": "date"},
                format="%Y-%m-%d",
            )
        }
        labels = {
            "title": "Назва галереї",
            "description": "Опис",
            "event_date": "Дата зйомки",
            "is_public": "Публічний доступ",
        }
