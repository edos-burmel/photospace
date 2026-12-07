from django import forms

from .models import Photo

MAX_FILES_PER_UPLOAD = 100
MAX_FILE_SIZE_MB = 15
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


class MultiImageInput(forms.ClearableFileInput):
    """
    Custom widget for handling multiple image uploads.
    """

    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    """
    Custom form field for handling multiple image uploads.
    """

    widget = MultiImageInput(attrs={"accept": "image/*", "class": "form-control"})

    def clean(self, data, initial=None):
        """
        Validate the uploaded files.
        """
        single_file_clean = super().clean

        if not data:
            return single_file_clean(None, initial)

        if not isinstance(data, (list, tuple)):
            data = [data]

        if len(data) > MAX_FILES_PER_UPLOAD:
            raise forms.ValidationError(
                f"За один раз можна завантажити не більше {MAX_FILES_PER_UPLOAD} файлів."
            )
        result = []
        for d in data:
            if d.size > MAX_FILE_SIZE_BYTES:
                raise forms.ValidationError(
                    f"Файл {d.name} перевищує максимальний розмір {MAX_FILE_SIZE_MB} МБ."
                )
            result.append(single_file_clean(d, initial))
        return result


class PhotoUploadForm(forms.Form):
    images = MultipleImageField(label="Завантажити фото", required=True)


class PhotoMetaForm(forms.ModelForm):
    class Meta:
        model = Photo
        fields = ("caption", "order")
        widgets = {
            "caption": forms.TextInput(
                attrs={
                    "class": "form-control form-control-sm",
                    "placeholder": "Підпис до фото",
                }
            ),
            "order": forms.NumberInput(
                attrs={
                    "class": "form-control form-control-sm",
                    "min": 0,
                }
            ),
        }
