from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from courses.models import Course
from .models import Student
from django.contrib.auth.decorators import login_required



def register_student(request):
    courses = Course.objects.all()
    error = ""

    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")
        roll_number = request.POST.get("roll_number", "").strip()
        course_id = request.POST.get("course")

        if not all([full_name, username, email, password,
                    confirm_password, roll_number, course_id]):
            error = "Please fill in all fields."

        elif password != confirm_password:
            error = "Passwords do not match."

        elif User.objects.filter(username=username).exists():
            error = "This username is already taken."

        elif User.objects.filter(email=email).exists():
            error = "This email is already registered."

        elif Student.objects.filter(roll_number=roll_number).exists():
            error = "This roll number is already registered."

        else:
            try:
                validate_password(password)

                course = Course.objects.get(id=course_id)

                with transaction.atomic():
                    user = User.objects.create_user(
                        username=username,
                        email=email,
                        password=password,
                        first_name=full_name
                    )

                    Student.objects.create(
                        user=user,
                        roll_number=roll_number,
                        course=course
                    )

                return redirect('login')

            except ValidationError as e:
                error = " ".join(e.messages)

            except (Course.DoesNotExist, ValueError):
                error = "Please select a valid course."

            except IntegrityError:
                error = "Registration details already exist."

    return render(request, 'students/register.html', {
        'courses': courses,
        'error': error
    })
    
@login_required
def student_list(request):

    if not (request.user.is_superuser or request.user.is_staff):
        return redirect('student_dashboard')

    students = Student.objects.select_related(
        'user', 'course'
    ).all().order_by('roll_number')

    return render(request, 'students/student_list.html', {
        'students': students
    })
    

@login_required
def student_profile(request):
    try:
        student = Student.objects.select_related(
            'user', 'course'
        ).get(user=request.user)
    except Student.DoesNotExist:
        return redirect('login')

    error = ""

    if request.method == "POST":
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip()

        if not full_name:
            error = "Full name is required."

        elif email and User.objects.filter(email=email).exclude(
            id=request.user.id
        ).exists():
            error = "This email is already registered."

        else:
            request.user.first_name = full_name
            request.user.email = email
            request.user.save()

            return redirect('student_profile')

    return render(request, 'students/profile.html', {
        'student': student,
        'error': error
    })
