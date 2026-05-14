"""
Management command: python manage.py seed

Creates:
  - 1 default teacher account (username: teacher1, password: teacher123)
  - 2 sample events
"""
import os, sys
# make sure Django settings are loaded when run standalone
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

from django.core.management.base import BaseCommand
from users.models import User
from events.models import Event
from django.utils import timezone
import datetime


class Command(BaseCommand):
    help = 'Seed the database with a default teacher and sample events.'

    def handle(self, *args, **options):
        # ── Teacher ──────────────────────────────────────────────
        if not User.objects.filter(username='teacher1').exists():
            User.objects.create_user(
                username   = 'teacher1',
                password   = 'teacher123',
                first_name = 'Admin',
                last_name  = 'Teacher',
                email      = 'teacher@college.edu',
                phone      = '9000000001',
                department = 'Computer Science',
                role       = User.TEACHER,
            )
            self.stdout.write(self.style.SUCCESS('✓ Teacher created  →  username: teacher1  password: teacher123'))
        else:
            self.stdout.write('  Teacher already exists.')

        # ── Sample events ─────────────────────────────────────────
        teacher = User.objects.get(username='teacher1')

        if Event.objects.count() == 0:
            today = datetime.date.today()

            Event.objects.create(
                title        = 'Coding Challenge 2025',
                description  = 'An inter-college competitive programming contest. Open to all CS/IT students.',
                date         = today + datetime.timedelta(days=7),
                time         = datetime.time(10, 0),
                venue        = 'Seminar Hall A',
                max_students = 60,
                status       = Event.UPCOMING,
                created_by   = teacher,
            )
            Event.objects.create(
                title        = 'Project Expo',
                description  = 'Showcase your semester projects to faculty and industry visitors.',
                date         = today + datetime.timedelta(days=14),
                time         = datetime.time(9, 0),
                venue        = 'Main Auditorium',
                max_students = 100,
                status       = Event.UPCOMING,
                created_by   = teacher,
            )
            self.stdout.write(self.style.SUCCESS('✓ 2 sample events created.'))
        else:
            self.stdout.write('  Events already exist.')

        self.stdout.write(self.style.SUCCESS('\n✅ Seeding complete!'))
