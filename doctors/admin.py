"""
Admin configuration for doctors app.
"""
from django.contrib import admin
from .models import Doctor


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    """
    Admin interface for Doctor model.
    """
    list_display = (
        'doctor_id', 'title', 'first_name', 'last_name', 'specialty',
        'phone_number', 'email', 'city', 'state', 'years_of_experience',
        'is_available', 'is_license_valid', 'is_active', 'created_by', 'created_at'
    )
    list_filter = (
        'title', 'gender', 'specialty', 'is_available', 'is_active',
        'accepts_insurance', 'city', 'state', 'country', 'license_state',
        'created_at'
    )
    search_fields = (
        'doctor_id', 'first_name', 'last_name', 'email', 'phone_number',
        'specialty', 'sub_specialty', 'medical_license_number',
        'medical_school', 'hospital_affiliations'
    )
    ordering = ('-created_at',)
    readonly_fields = (
        'doctor_id', 'age', 'is_license_valid', 'created_at', 'updated_at'
    )
    
    fieldsets = (
        ('Basic Information', {
            'fields': (
                'doctor_id', 'title', 'first_name', 'last_name',
                'date_of_birth', 'age', 'gender'
            )
        }),
        ('Contact Information', {
            'fields': (
                'email', 'phone_number', 'office_phone', 'address',
                'city', 'state', 'zip_code', 'country'
            )
        }),
        ('Professional Information', {
            'fields': (
                'specialty', 'sub_specialty', 'medical_license_number',
                'license_state', 'license_expiry_date', 'is_license_valid',
                'board_certifications'
            )
        }),
        ('Education and Experience', {
            'fields': (
                'medical_school', 'graduation_year', 'residency',
                'fellowship', 'years_of_experience'
            )
        }),
        ('Hospital/Clinic Affiliations', {
            'fields': (
                'hospital_affiliations', 'current_position', 'department'
            ),
            'classes': ('collapse',)
        }),
        ('Practice Information', {
            'fields': (
                'consultation_fee', 'languages_spoken', 'biography',
                'consultation_hours'
            ),
            'classes': ('collapse',)
        }),
        ('Availability', {
            'fields': ('is_available', 'accepts_insurance')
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
    
    def is_license_valid(self, obj):
        """Display license validity status."""
        return obj.is_license_valid
    is_license_valid.boolean = True
    is_license_valid.short_description = 'License Valid'
    
    def has_change_permission(self, request, obj=None):
        """Allow users to only edit their own doctors."""
        if obj is not None and not request.user.is_superuser:
            return obj.created_by == request.user
        return super().has_change_permission(request, obj)
    
    def has_delete_permission(self, request, obj=None):
        """Allow users to only delete their own doctors."""
        if obj is not None and not request.user.is_superuser:
            return obj.created_by == request.user
        return super().has_delete_permission(request, obj)
    
    def save_model(self, request, obj, form, change):
        """Set created_by to current user for new doctors."""
        if not change:  # New object
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
