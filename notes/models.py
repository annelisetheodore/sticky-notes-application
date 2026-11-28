from django.db import models


class StickyNote(models.Model):
    """
    Represents a sticky note in the application.
    """

    title = models.CharField(max_length=200)
    content = models.TextField()

    def __str__(self):
        return self.title
