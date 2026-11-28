from django import forms
from .models import StickyNote


class StickyNoteForm(forms.ModelForm):
    """
    Form for creating and updating sticky notes.
    """

    class Meta:
        model = StickyNote
        fields = ["title", "content"]
