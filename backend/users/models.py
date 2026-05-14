"""
users/models.py

Two roles:
  - TEACHER  → pre-registered, can manage everything
  - STUDENT  → self-registers, can register for events
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    TEACHER = 'teacher'
    STUDENT = 'student'
    ROLE_CHOICES = [(TEACHER, 'Teacher'), (STUDENT, 'Student')]

    role        = models.CharField(max_length=10, choices=ROLE_CHOICES, default=STUDENT)
    phone       = models.CharField(max_length=15, blank=True)
    department  = models.CharField(max_length=100, blank=True)
    is_blocked  = models.BooleanField(default=False)   # teachers can block students
    profile_pic = models.ImageField(upload_to='profiles/', null=True, blank=True)

    def __str__(self):
        return f"{self.username} ({self.role})"

    @property
    def is_teacher(self):
        return self.role == self.TEACHER

    @property
    def is_student(self):
        return self.role == self.STUDENT
