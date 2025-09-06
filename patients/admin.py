"""
Admin configuration for patients app.
"""
from django.contrib import admin
from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    """
    Admin interface for Patient model.
    """
    list_display = (
        'patient_id', 'first_name', 'last_name', 'age', 'gender',
        'phone_number', 'city', 'state', 'blood_type', 'is_active',
        'created_by', 'created_at'
    )
    list_filter = (
        'gender', 'blood_type', 'marital_status', 'is_active',
        'city', 'state', 'country', 'created_at'
    )
    search_fields = (
        'patient_id', 'first_name', 'last_name', 'email', 'phone_number',
        'emergency_contact_name', 'insurance_policy_number'
    )
    ordering = ('-created_at',)
    readonly_fields = ('patient_id', 'age', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': (
                'patient_id', 'first_name', 'last_name', 'date_of_birth',
                'age', 'gender'
            )
        }),
        ('Contact Information', {
            'fields': (
                'email', 'phone_number', 'address', 'city', 'state',
                'zip_code', 'country'
            )
        }),
        ('Medical Information', {
            'fields': (
                'blood_type', 'weight', 'height', 'allergies',
                'medical_history', 'current_medications'
            )
        }),
        ('Personal Information', {
            'fields': ('marital_status', 'occupation'),
            'classes': ('collapse',)
        }),
        ('Emergency Contact', {
            'fields': (
                'emergency_contact_name', 'emergency_contact_relationship',
                'emergency_contact_phone'
            )
        }),
        ('Insurance Information', {
            'fields': ('insurance_provider', 'insurance_policy_number'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('created_by', 'is_active', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related('created_by')
    
    def created_by(self, obj):
        """Display created_by user's full name."""
        return obj.created_by.get_full_name() or obj.created_by.username
    created_by.short_description = 'Created By'
    
    def has_change_permission(self, request, obj=None):
        """Allow users to only edit their own patients."""
        if obj is not None and not request.user.is_superuser:
            return obj.created_by == request.user
        return super().has_change_permission(request, obj)
    
    def has_delete_permission(self, request, obj=None):
        """Allow users to only delete their own patients."""
        if obj is not None and not request.user.is_superuser:
            return obj.created_by == request.user
        return super().has_delete_permission(request, obj)
    
    def save_model(self, request, obj, form, change):
        """Set created_by to current user for new patients."""
        if not change:  # New object
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
