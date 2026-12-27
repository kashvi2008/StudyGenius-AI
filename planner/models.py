from django.db import models


class Subject(models.Model):
    name = models.CharField(max_length=100)
    exam_date = models.DateField()
    hours_per_day = models.PositiveIntegerField()
    difficulty = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class StudySession(models.Model):
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="sessions"
    )
    study_date = models.DateField()
    hours = models.PositiveIntegerField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.subject.name} - {self.study_date} - {self.start_time}"