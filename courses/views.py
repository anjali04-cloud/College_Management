from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from teachers.models import Teacher
from .models import Course


@login_required
def course_list(request):

    if not Teacher.objects.filter(user=request.user).exists():
        return redirect('login')

    error = ""

    if request.method == "POST":
        course_name = request.POST.get("course_name")
        course_code = request.POST.get("course_code")
        duration = request.POST.get("duration")
        description = request.POST.get("description")

        if Course.objects.filter(course_code=course_code).exists():
            error = "This course code already exists. Please use a different code."
        else:
            Course.objects.create(
                course_name=course_name,
                course_code=course_code,
                duration=duration,
                description=description
            )
            return redirect('course_list')

    courses = Course.objects.all()

    return render(request, 'courses/course_list.html', {
        'courses': courses,
        'error': error
    })
from students.models import Student


@login_required
def my_course(request):

    try:
        student = Student.objects.select_related('course').get(
            user=request.user
        )
    except Student.DoesNotExist:
        return redirect('login')

    return render(request, 'courses/my_course.html', {
        'student': student,
        'course': student.course
    })