from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_student, name='register'),
    path('list/', views.student_list, name='student_list'),
    path('profile/', views.student_profile, name='student_profile'),
]