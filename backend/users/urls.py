"""
users/urls.py
"""
from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('login/',           views.login_view,      name='login'),
    path('logout/',          views.logout_view,      name='logout'),
    path('register/',        views.register_student, name='register-student'),
    path('check-username/',  views.check_username,   name='check-username'),

    # Profile
    path('me/',              views.me,               name='me'),
    path('change-password/', views.change_password,  name='change-password'),

    # Teacher management
    path('teachers/',                    views.add_teacher,    name='add-teacher'),
    path('students/',                    views.list_students,  name='list-students'),
    path('students/<int:pk>/block/',     views.block_student,  name='block-student'),
    path('students/<int:pk>/unblock/',   views.unblock_student,name='unblock-student'),
]
