"""
events/serializers.py
"""
from rest_framework import serializers
from .models import Event, Registration, Schedule, Result
from users.serializers import UserSerializer


class ScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Schedule
        fields = ['id', 'title', 'start_time', 'end_time', 'description']


class ResultSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Result
        fields = ['id', 'position', 'score', 'remarks', 'published_at']


class EventSerializer(serializers.ModelSerializer):
    schedules        = ScheduleSerializer(many=True, read_only=True)
    registered_count = serializers.IntegerField(read_only=True)
    created_by_name  = serializers.SerializerMethodField()

    class Meta:
        model  = Event
        fields = ['id', 'title', 'description', 'date', 'time', 'venue',
                  'max_students', 'status', 'registered_count',
                  'created_by_name', 'created_at', 'schedules']

    def get_created_by_name(self, obj):
        if obj.created_by:
            return f"{obj.created_by.first_name} {obj.created_by.last_name}".strip() or obj.created_by.username
        return "N/A"


class RegistrationSerializer(serializers.ModelSerializer):
    event_title  = serializers.CharField(source='event.title',  read_only=True)
    event_date   = serializers.DateField(source='event.date',   read_only=True)
    event_venue  = serializers.CharField(source='event.venue',  read_only=True)
    student_name = serializers.SerializerMethodField()
    student_id   = serializers.IntegerField(source='student.id', read_only=True)
    result       = ResultSerializer(read_only=True)

    class Meta:
        model  = Registration
        fields = ['id', 'student_id', 'student_name', 'event', 'event_title',
                  'event_date', 'event_venue', 'leader_name', 'phone',
                  'status', 'note', 'registered_at', 'result']
        # `event` is provided via the URL in the register endpoint, so mark it read-only
        read_only_fields = ['status', 'note', 'student_id', 'student_name', 'event']

    def get_student_name(self, obj):
        return f"{obj.student.first_name} {obj.student.last_name}".strip() or obj.student.username
