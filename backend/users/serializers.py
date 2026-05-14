"""
users/serializers.py
"""
from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User


class UserSerializer(serializers.ModelSerializer):
    """Read-only public profile."""
    class Meta:
        model  = User
        fields = ['id', 'username', 'first_name', 'last_name',
                  'email', 'phone', 'department', 'role',
                  'is_blocked', 'profile_pic']
        read_only_fields = ['role', 'is_blocked']


class StudentRegisterSerializer(serializers.ModelSerializer):
    """Used when a new student signs up."""
    password = serializers.CharField(write_only=True, min_length=4)

    class Meta:
        model  = User
        fields = ['username', 'password', 'first_name', 'last_name',
                  'email', 'phone', 'department']

    def create(self, validated_data):
        user = User.objects.create_user(
            role=User.STUDENT,
            **validated_data
        )
        return user


class TeacherCreateSerializer(serializers.ModelSerializer):
    """Only teachers can call this – creates another teacher account."""
    password = serializers.CharField(write_only=True, min_length=4)

    class Meta:
        model  = User
        fields = ['username', 'password', 'first_name', 'last_name',
                  'email', 'phone', 'department']

    def create(self, validated_data):
        user = User.objects.create_user(
            role=User.TEACHER,
            **validated_data
        )
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(**data)
        if not user:
            raise serializers.ValidationError("Invalid username or password.")
        if user.is_blocked:
            raise serializers.ValidationError("Your account has been blocked.")
        data['user'] = user
        return data


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=4)

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect.")
        return value
