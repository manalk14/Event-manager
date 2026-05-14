from django.contrib import admin
from .models import Event, Registration, Schedule, Result

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display  = ('title', 'date', 'venue', 'status', 'registered_count')
    list_filter   = ('status',)

@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ('student', 'event', 'leader_name', 'status', 'registered_at')
    list_filter  = ('status',)

@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ('event', 'title', 'start_time', 'end_time')

@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ('registration', 'position', 'score')
