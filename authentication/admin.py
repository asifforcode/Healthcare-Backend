"""
Admin configuration for authentication app.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Custom admin interface for User model.
    """
    list_display = (
        'email', 'username', 'first_name', 'last_name', 'role',
        'is_verified', 'is_active', 'is_staff', 'date_joined'
    )
    list_filter = (
        'role', 'is_verified', 'is_active', 'is_staff', 'is_superuser',
        'date_joined', 'last_login'
    )
    search_fields = ('email', 'username', 'first_name', 'last_name', 'phone_number')
    ordering = ('-date_joined',)
    
    fieldsets = (
        (None, {
            'fields': ('username', 'email', 'password')
        }),
        ('Personal info', {
            'fields': (
                'first_name', 'last_name', 'phone_number', 'date_of_birth',
                'address', 'profile_picture'
            )
        }),
        ('Healthcare info', {
            'fields': ('role', 'is_verified')
        }),
        ('Emergency contact', {
            'fields': ('emergency_contact_name', 'emergency_contact_phone'),
            'classes': ('collapse',)
        }),
        ('Permissions', {
            'fields': (
                'is_active', 'is_staff', 'is_superuser',
                'groups', 'user_permissions'
            ),
            'classes': ('collapse',)
        }),
        ('Important dates', {
            'fields': ('last_login', 'date_joined'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username', 'email', 'first_name', 'last_name',
                'role', 'password1', 'password2'
            ),
        }),
    )
    
    readonly_fields = ('date_joined', 'last_login', 'created_at', 'updated_at')
    
    def get_queryset(self, request):
        """Override to show additional info in list view."""
        return super().get_queryset(request).select_related()
