
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from students.models import Student
from teachers.models import Teacher
from django.contrib.auth.models import User
from django.db.models import Q

def login_view(request):
    error = ""

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            if user.is_superuser or user.is_staff:
                return redirect("dashboard")

            elif Teacher.objects.filter(user=user).exists():
                return redirect("teacher_dashboard")

            else:
                return redirect("student_dashboard")

        else:
            error = "Invalid username or password"

    return render(request, "accounts/login.html", {"error": error})


@login_required
def dashboard(request):
    if not (request.user.is_superuser or request.user.is_staff):
        return redirect("student_dashboard")

    return render(request, "accounts/dashboard.html")


@login_required
def student_dashboard(request):
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        logout(request)
        return redirect("login")

    return render(request, "students/dashboard.html", {
        "student": student
    })


def logout_view(request):
    if request.method == "POST":
        logout(request)
        return redirect("login")

    return redirect("dashboard")


@login_required
def change_password(request):
    error = ""
    success = ""

    if request.method == "POST":
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if not request.user.check_password(current_password):
            error = "Current password is incorrect."

        elif new_password != confirm_password:
            error = "New passwords do not match."

        else:
            try:
                validate_password(new_password, request.user)

                request.user.set_password(new_password)
                request.user.save()

                update_session_auth_hash(request, request.user)

                success = "Password changed successfully."

            except ValidationError as e:
                error = " ".join(e.messages)

    return render(request, 'accounts/change_password.html', {
        'error': error,
        'success': success
    })

@login_required
def manage_users(request):
    if not (request.user.is_staff or request.user.is_superuser):
        return redirect('login')

    search_query = request.GET.get('search', '')

    users = User.objects.all().order_by('username')

    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    for user in users:
        if Teacher.objects.filter(user=user).exists():
            user.account_role = "Teacher"
        elif Student.objects.filter(user=user).exists():
            user.account_role = "Student"
        else:
            user.account_role = "Admin"

    return render(request, 'accounts/manage_users.html', {
        'users': users,
        'search_query': search_query
    })
    
@login_required
def toggle_user_status(request, user_id):
    if not (request.user.is_staff or request.user.is_superuser):
        return redirect('login')

    if request.method == "POST":
        try:
            user = User.objects.get(id=user_id)

            # Prevent changing your own account
            # or another superuser account
            if user.id != request.user.id and not user.is_superuser:
                user.is_active = not user.is_active
                user.save()

        except User.DoesNotExist:
            pass

    return redirect('manage_users')

