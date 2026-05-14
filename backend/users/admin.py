from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display  = ('username', 'role', 'first_name', 'last_name', 'phone', 'is_blocked')
    list_filter   = ('role', 'is_blocked')
    fieldsets     = BaseUserAdmin.fieldsets + (
        ('Extra', {'fields': ('role', 'phone', 'department', 'is_blocked', 'profile_pic')}),
    )
