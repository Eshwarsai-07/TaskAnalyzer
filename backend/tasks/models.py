from django.db import models


class Task(models.Model):
    """
    Basic Task model aligned with the assignment structure.
    The APIs work directly on JSON input, so this model is optional,
    but it shows how tasks could be stored.
    """

    title = models.CharField(max_length=255)
    due_date = models.DateField(null=True, blank=True)
    estimated_hours = models.FloatField(null=True, blank=True)
    importance = models.IntegerField(default=5)  # 1–10 scale
    dependencies = models.CharField(
        max_length=255,
        blank=True,
        help_text="Comma-separated IDs this task depends on",
    )

    def __str__(self):
        return self.title
