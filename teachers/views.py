
import uuid

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Teacher


def teacher_register(request):

    error = ""

    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")

        if not all([full_name, username, email, password, confirm_password]):
            error = "Please fill in all fields."

        elif password != confirm_password:
            error = "Passwords do not match."

        elif User.objects.filter(username=username).exists():
            error = "This username is already taken."

        elif User.objects.filter(email=email).exists():
            error = "This email is already registered."

        else:
            try:
                validate_password(password)

                with transaction.atomic():
                    user = User.objects.create_user(
                        username=username,
                        email=email,
                        password=password,
                        first_name=full_name
                    )

                    employee_id = "TCH" + uuid.uuid4().hex[:8].upper()

                    Teacher.objects.create(
                        user=user,
                        employee_id=employee_id
                    )

                return redirect('login')

            except ValidationError as e:
                error = " ".join(e.messages)

    return render(request, 'teachers/register.html', {
        'error': error
    })


@login_required
def teacher_dashboard(request):

    try:
        teacher = Teacher.objects.get(user=request.user)
    except Teacher.DoesNotExist:
        return redirect('login')

    return render(request, 'teachers/dashboard.html', {
        'teacher': teacher
    })


@login_required
def teacher_profile(request):
    try:
        teacher = Teacher.objects.select_related('user').get(
            user=request.user
        )
    except Teacher.DoesNotExist:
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

            return redirect('teacher_profile')

    return render(request, 'teachers/profile.html', {
        'teacher': teacher,
        'error': error
    })
