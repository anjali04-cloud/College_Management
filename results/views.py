from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from students.models import Student
from teachers.models import Teacher
from .models import Result


@login_required
def result_list(request):

    if not Teacher.objects.filter(user=request.user).exists():
        return redirect('login')

    error = ""

    if request.method == "POST":
        student_id = request.POST.get('student')
        subject = request.POST.get('subject', '').strip()
        total_marks = request.POST.get('total_marks')
        marks_obtained = request.POST.get('marks_obtained')
        exam_date = request.POST.get('exam_date')

        try:
            student = Student.objects.get(id=student_id)
            total = int(total_marks)
            obtained = int(marks_obtained)

            if not subject or not exam_date:
                error = "Please fill in all fields."
            elif total <= 0 or obtained < 0 or obtained > total:
                error = "Please enter valid marks."
            else:
                Result.objects.create(
                    student=student,
                    subject=subject,
                    total_marks=total,
                    marks_obtained=obtained,
                    exam_date=exam_date
                )
                return redirect('result_list')

        except (Student.DoesNotExist, ValueError, TypeError):
            error = "Please enter valid student and marks details."

    students = Student.objects.select_related('user').all()

    results = Result.objects.select_related(
        'student', 'student__user'
    ).all().order_by('-exam_date')

    return render(request, 'results/result_list.html', {
        'students': students,
        'results': results,
        'error': error
    })
@login_required
def student_results(request):

    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        return redirect('login')

    results = Result.objects.filter(
        student=student
    ).order_by('-exam_date')

    return render(request, 'results/student_results.html', {
        'student': student,
        'results': results
    })