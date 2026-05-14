"""
users/views.py
─────────────
Endpoint summary
  POST /api/auth/login/             → login (student or teacher)
  POST /api/auth/logout/            → logout
  POST /api/auth/register/          → student self-register
  GET  /api/auth/me/                → get logged-in user profile
  PUT  /api/auth/me/                → update profile
  POST /api/auth/change-password/   → change own password
  GET  /api/auth/check-username/    → check if username exists
  POST /api/auth/teachers/          → teacher adds another teacher [teacher only]
  GET  /api/auth/students/          → list all students           [teacher only]
  POST /api/auth/students/<id>/block/   → block a student         [teacher only]
  POST /api/auth/students/<id>/unblock/ → unblock a student       [teacher only]
"""
from django.contrib.auth import login, logout
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import User
from .serializers import (
    UserSerializer, StudentRegisterSerializer,
    TeacherCreateSerializer, LoginSerializer, ChangePasswordSerializer
)


# ── helpers ─────────────────────────────────────────────────────
def teacher_required(request):
    """Returns an error Response if the user is not a teacher, else None."""
    if not request.user.is_authenticated or not request.user.is_teacher:
        return Response({'error': 'Teacher access required.'},
                        status=status.HTTP_403_FORBIDDEN)
    return None


# ── Auth ────────────────────────────────────────────────────────
@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        login(request, user)
        return Response({'message': 'Login successful.',
                         'user': UserSerializer(user).data})
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def logout_view(request):
    logout(request)
    return Response({'message': 'Logged out.'})


@api_view(['POST'])
@permission_classes([AllowAny])
def register_student(request):
    serializer = StudentRegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        login(request, user)
        return Response({'message': 'Registered successfully.',
                         'user': UserSerializer(user).data},
                        status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([AllowAny])
def check_username(request):
    """Returns {exists: true/false} — frontend uses this to show Register button."""
    username = request.query_params.get('username', '')
    exists   = User.objects.filter(username=username).exists()
    return Response({'exists': exists})


# ── Profile ─────────────────────────────────────────────────────
@api_view(['GET', 'PUT'])
def me(request):
    user = request.user
    if request.method == 'GET':
        return Response(UserSerializer(user).data)

    serializer = UserSerializer(user, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def change_password(request):
    serializer = ChangePasswordSerializer(data=request.data,
                                          context={'request': request})
    if serializer.is_valid():
        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save()
        # re-login so the session stays alive
        login(request, request.user)
        return Response({'message': 'Password changed.'})
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ── Teacher: add another teacher ────────────────────────────────
@api_view(['POST'])
def add_teacher(request):
    err = teacher_required(request)
    if err:
        return err
    serializer = TeacherCreateSerializer(data=request.data)
    if serializer.is_valid():
        teacher = serializer.save()
        return Response({'message': 'Teacher account created.',
                         'user': UserSerializer(teacher).data},
                        status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ── Teacher: manage students ─────────────────────────────────────
@api_view(['GET'])
def list_students(request):
    err = teacher_required(request)
    if err:
        return err
    students = User.objects.filter(role=User.STUDENT).order_by('first_name')
    return Response(UserSerializer(students, many=True).data)


@api_view(['POST'])
def block_student(request, pk):
    err = teacher_required(request)
    if err:
        return err
    try:
        student = User.objects.get(pk=pk, role=User.STUDENT)
    except User.DoesNotExist:
        return Response({'error': 'Student not found.'}, status=404)
    student.is_blocked = True
    student.save()
    return Response({'message': f'{student.username} blocked.'})


@api_view(['POST'])
def unblock_student(request, pk):
    err = teacher_required(request)
    if err:
        return err
    try:
        student = User.objects.get(pk=pk, role=User.STUDENT)
    except User.DoesNotExist:
        return Response({'error': 'Student not found.'}, status=404)
    student.is_blocked = False
    student.save()
    return Response({'message': f'{student.username} unblocked.'})
