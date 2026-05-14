"""
events/models.py

Event          – created & managed by teachers
Registration   – student registers for an event
Schedule       – teacher adds schedule items to an event
Result         – teacher publishes results per student per event
"""
from django.db import models
from django.conf import settings


class Event(models.Model):
    UPCOMING   = 'upcoming'
    ONGOING    = 'ongoing'
    COMPLETED  = 'completed'
    STATUS_CHOICES = [
        (UPCOMING,  'Upcoming'),
        (ONGOING,   'Ongoing'),
        (COMPLETED, 'Completed'),
    ]

    title        = models.CharField(max_length=200)
    description  = models.TextField()
    date         = models.DateField()
    time         = models.TimeField()
    venue        = models.CharField(max_length=200)
    max_students = models.PositiveIntegerField(default=50)
    status       = models.CharField(max_length=20, choices=STATUS_CHOICES, default=UPCOMING)
    created_by   = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_events'
    )
    created_at   = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    @property
    def registered_count(self):
        return self.registrations.filter(status__in=['approved', 'pending']).count()


class Registration(models.Model):
    PENDING  = 'pending'
    APPROVED = 'approved'
    REJECTED = 'rejected'
    STATUS_CHOICES = [
        (PENDING,  'Pending'),
        (APPROVED, 'Approved'),
        (REJECTED, 'Rejected'),
    ]

    student      = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='registrations'
    )
    event        = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='registrations'
    )
    leader_name  = models.CharField(max_length=100)   # team/individual leader name
    phone        = models.CharField(max_length=15)
    status       = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PENDING)
    registered_at= models.DateTimeField(auto_now_add=True)
    note         = models.TextField(blank=True)        # teacher can add a note on approve/reject

    class Meta:
        unique_together = ('student', 'event')          # one registration per student per event

    def __str__(self):
        return f"{self.student.username} → {self.event.title} [{self.status}]"


class Schedule(models.Model):
    event       = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='schedules')
    title       = models.CharField(max_length=200)
    start_time  = models.DateTimeField()
    end_time    = models.DateTimeField()
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['start_time']

    def __str__(self):
        return f"{self.event.title} – {self.title}"


class Result(models.Model):
    registration = models.OneToOneField(
        Registration,
        on_delete=models.CASCADE,
        related_name='result'
    )
    position     = models.CharField(max_length=50, blank=True)   # e.g. "1st Place", "Participant"
    score        = models.CharField(max_length=50, blank=True)
    remarks      = models.TextField(blank=True)
    published_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Result: {self.registration}"
