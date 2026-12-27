from django.contrib.auth.models import User
from django.db import models


class StudyMaterial(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="study_materials",
        null=True,
        blank=True,
    )

    file = models.FileField(upload_to="study_materials/")
    file_name = models.CharField(max_length=255)
    extracted_text = models.TextField(blank=True)
    summary = models.TextField(blank=True)
    flashcards = models.JSONField(default=list, blank=True)
    quiz = models.JSONField(default=list, blank=True)
    revision_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.file_name
