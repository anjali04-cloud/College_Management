from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.utils.dateparse import parse_date
from students.models import Student
from teachers.models import Teacher
from .models import Attendance


@login_required
def attendance_list(request):

    if not Teacher.objects.filter(user=request.user).exists():
        return redirect('login')

    selected_date = timezone.localdate()

    if request.method == "POST":
        selected_date = parse_date(request.POST.get('date', ''))

        if selected_date:
            students = Student.objects.all()

            for student in students:
                status = request.POST.get(f'status_{student.id}')

                if status in ['Present', 'Absent']:
                    Attendance.objects.update_or_create(
                        student=student,
                        date=selected_date,
                        defaults={'status': status}
                    )

            return redirect('attendance_list')

    students = Student.objects.select_related('user', 'course').all()

    attendance_records = {
        record.student_id: record.status
        for record in Attendance.objects.filter(date=selected_date)
    }

    for student in students:
        student.attendance_status = attendance_records.get(
            student.id, "Present"
        )

    return render(request, 'attendance/attendance_list.html', {
        'students': students,
        'selected_date': selected_date,
        'attendance_records': attendance_records
    })


@login_required
def student_attendance(request):

    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        return redirect('login')

    records = Attendance.objects.filter(
        student=student
    ).order_by('-date')

    return render(request, 'attendance/student_attendance.html', {
        'student': student,
        'records': records
    })