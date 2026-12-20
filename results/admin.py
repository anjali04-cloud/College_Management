
from django.contrib import admin
from .models import Result


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'subject',
        'marks_obtained',
        'total_marks',
        'exam_date'
    )

    list_filter = ('subject', 'exam_date')

    search_fields = (
        'student__user__username',
        'student__roll_number',
        'subject'
    )
