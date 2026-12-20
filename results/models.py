from django.db import models
from students.models import Student


class Result(models.Model):

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE
    )

    subject = models.CharField(max_length=100)

    total_marks = models.PositiveIntegerField(default=100)

    marks_obtained = models.PositiveIntegerField()

    exam_date = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def percentage(self):
        if self.total_marks > 0:
            return round(
                (self.marks_obtained / self.total_marks) * 100, 2
            )
        return 0

    @property
    def grade(self):
        percentage = self.percentage

        if percentage >= 90:
            return 'A+'
        elif percentage >= 80:
            return 'A'
        elif percentage >= 70:
            return 'B'
        elif percentage >= 60:
            return 'C'
        elif percentage >= 40:
            return 'D'
        else:
            return 'F'

    def __str__(self):
        return f"{self.student.user.username} - {self.subject}"