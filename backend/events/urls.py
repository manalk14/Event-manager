"""
events/urls.py
"""
from django.urls import path
from . import views

urlpatterns = [
    # Events CRUD
    path('',                                  views.event_list_create,    name='event-list'),
    path('<int:pk>/',                          views.event_detail,         name='event-detail'),

    # Schedules
    path('<int:pk>/schedules/',                views.add_schedule,         name='add-schedule'),
    path('schedules/<int:pk>/',                views.delete_schedule,      name='delete-schedule'),

    # Registrations
    path('<int:pk>/register/',                 views.register_for_event,   name='register-event'),
    path('my-registrations/',                  views.my_registrations,     name='my-registrations'),
    path('registrations/',                     views.all_registrations,    name='all-registrations'),
    path('registrations/<int:pk>/approve/',    views.approve_registration, name='approve-reg'),
    path('registrations/<int:pk>/reject/',     views.reject_registration,  name='reject-reg'),

    # Results
    path('registrations/<int:pk>/result/',     views.publish_result,       name='publish-result'),
]
