from django.urls import path
from . import views

urlpatterns = [
    path('', views.result_list, name='result_list'),
    path('my-results/', views.student_results, name='student_results'),
]