"""
events/views.py
───────────────
Endpoint summary

EVENTS (public read, teacher write)
  GET    /api/events/                    list all events
  POST   /api/events/                    create event           [teacher]
  GET    /api/events/<id>/               event detail
  PUT    /api/events/<id>/               update event           [teacher]
  DELETE /api/events/<id>/               delete event           [teacher]

SCHEDULE
  POST   /api/events/<id>/schedules/     add schedule item      [teacher]
  DELETE /api/events/schedules/<id>/     delete schedule item   [teacher]

REGISTRATIONS
  POST   /api/events/<id>/register/      student registers
  GET    /api/events/my-registrations/   student's own list
  GET    /api/events/registrations/      all registrations      [teacher]
  POST   /api/events/registrations/<id>/approve/  [teacher]
  POST   /api/events/registrations/<id>/reject/   [teacher]

RESULTS
  POST   /api/events/registrations/<id>/result/   publish result [teacher]
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from .models import Event, Registration, Schedule, Result
from .serializers import (
    EventSerializer, RegistrationSerializer,
    ScheduleSerializer, ResultSerializer
)


def teacher_required(request):
    if not request.user.is_authenticated or not request.user.is_teacher:
        return Response({'error': 'Teacher access required.'},
                        status=status.HTTP_403_FORBIDDEN)
    return None


# ── Events ───────────────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticatedOrReadOnly])
def event_list_create(request):
    if request.method == 'GET':
        events = Event.objects.all().order_by('-date')
        return Response(EventSerializer(events, many=True).data)

    # POST – teacher only
    err = teacher_required(request)
    if err:
        return err
    serializer = EventSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(created_by=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticatedOrReadOnly])
def event_detail(request, pk):
    try:
        event = Event.objects.get(pk=pk)
    except Event.DoesNotExist:
        return Response({'error': 'Event not found.'}, status=404)

    if request.method == 'GET':
        return Response(EventSerializer(event).data)

    err = teacher_required(request)
    if err:
        return err

    if request.method == 'PUT':
        serializer = EventSerializer(event, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        event.delete()
        return Response({'message': 'Event deleted.'})


# ── Schedules ────────────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_schedule(request, pk):
    err = teacher_required(request)
    if err:
        return err
    try:
        event = Event.objects.get(pk=pk)
    except Event.DoesNotExist:
        return Response({'error': 'Event not found.'}, status=404)

    serializer = ScheduleSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(event=event)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_schedule(request, pk):
    err = teacher_required(request)
    if err:
        return err
    try:
        schedule = Schedule.objects.get(pk=pk)
    except Schedule.DoesNotExist:
        return Response({'error': 'Schedule item not found.'}, status=404)
    schedule.delete()
    return Response({'message': 'Schedule item deleted.'})


# ── Registrations ────────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def register_for_event(request, pk):
    """Student registers for an event."""
    if request.user.is_teacher:
        return Response({'error': 'Teachers cannot register for events.'},
                        status=status.HTTP_400_BAD_REQUEST)
    if request.user.is_blocked:
        return Response({'error': 'Your account is blocked.'},
                        status=status.HTTP_403_FORBIDDEN)

    try:
        event = Event.objects.get(pk=pk)
    except Event.DoesNotExist:
        return Response({'error': 'Event not found.'}, status=404)

    if Registration.objects.filter(student=request.user, event=event).exists():
        return Response({'error': 'You have already registered for this event.'},
                        status=status.HTTP_400_BAD_REQUEST)

    serializer = RegistrationSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(student=request.user, event=event)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_registrations(request):
    """Student sees their own registrations."""
    regs = Registration.objects.filter(student=request.user).order_by('-registered_at')
    return Response(RegistrationSerializer(regs, many=True).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def all_registrations(request):
    """Teacher sees all registrations (can filter by event)."""
    err = teacher_required(request)
    if err:
        return err
    event_id = request.query_params.get('event')
    regs     = Registration.objects.all().order_by('-registered_at')
    if event_id:
        regs = regs.filter(event_id=event_id)
    return Response(RegistrationSerializer(regs, many=True).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def approve_registration(request, pk):
    err = teacher_required(request)
    if err:
        return err
    try:
        reg = Registration.objects.get(pk=pk)
    except Registration.DoesNotExist:
        return Response({'error': 'Registration not found.'}, status=404)
    reg.status = Registration.APPROVED
    reg.note   = request.data.get('note', '')
    reg.save()
    return Response({'message': 'Registration approved.'})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def reject_registration(request, pk):
    err = teacher_required(request)
    if err:
        return err
    try:
        reg = Registration.objects.get(pk=pk)
    except Registration.DoesNotExist:
        return Response({'error': 'Registration not found.'}, status=404)
    reg.status = Registration.REJECTED
    reg.note   = request.data.get('note', '')
    reg.save()
    return Response({'message': 'Registration rejected.'})


# ── Results ──────────────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def publish_result(request, pk):
    """Teacher publishes / updates result for a registration."""
    err = teacher_required(request)
    if err:
        return err
    try:
        reg = Registration.objects.get(pk=pk)
    except Registration.DoesNotExist:
        return Response({'error': 'Registration not found.'}, status=404)

    result, _ = Result.objects.get_or_create(registration=reg)
    serializer = ResultSerializer(result, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
