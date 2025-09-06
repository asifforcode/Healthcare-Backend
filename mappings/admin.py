"""
Admin configuration for mappings app.
"""
from django.contrib import admin
from .models import PatientDoctorMapping
from patients.models import Patient
from doctors.models import Doctor


@admin.register(PatientDoctorMapping)
class PatientDoctorMappingAdmin(admin.ModelAdmin):
    """
    Admin interface for PatientDoctorMapping model.
    """
    list_display = (
        'id', 'patient_name', 'doctor_name', 'relationship_type',
        'status', 'priority', 'start_date', 'end_date',
        'is_relationship_active', 'created_by', 'created_at'
    )
    list_filter = (
        'relationship_type', 'status', 'priority', 'is_active',
        'start_date', 'end_date', 'created_at'
    )
    search_fields = (
        'patient__first_name', 'patient__last_name', 'patient__patient_id',
        'doctor__first_name', 'doctor__last_name', 'doctor__doctor_id',
        'doctor__specialty', 'primary_condition'
    )
    ordering = ('-created_at',)
    readonly_fields = (
        'is_relationship_active', 'relationship_duration',
        'created_at', 'updated_at'
    )
    
    fieldsets = (
        ('Relationship Information', {
            'fields': (
                'patient', 'doctor', 'relationship_type', 'status', 'priority'
            )
        }),
        ('Date Information', {
            'fields': (
                'start_date', 'end_date', 'is_relationship_active',
                'relationship_duration'
            )
        }),
        ('Medical Information', {
            'fields': ('primary_condition', 'treatment_plan', 'notes')
        }),
        ('Appointment Information', {
            'fields': ('next_appointment_date', 'last_visit_date'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('created_by', 'is_active', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related(
            'patient', 'doctor', 'created_by'
        )
    
    def patient_name(self, obj):
        """Display patient's full name."""
        return obj.patient.full_name
    patient_name.short_description = 'Patient'
    
    def doctor_name(self, obj):
        """Display doctor's full name."""
        return obj.doctor.full_name
    doctor_name.short_description = 'Doctor'
    
    def created_by(self, obj):
        """Display created_by user's full name."""
        return obj.created_by.get_full_name() or obj.created_by.username
    created_by.short_description = 'Created By'
    
    def is_relationship_active(self, obj):
        """Display relationship active status."""
        return obj.is_relationship_active
    is_relationship_active.boolean = True
    is_relationship_active.short_description = 'Active Relationship'
    
    def has_change_permission(self, request, obj=None):
        """Allow users to only edit their own mappings."""
        if obj is not None and not request.user.is_superuser:
            return obj.created_by == request.user
        return super().has_change_permission(request, obj)
    
    def has_delete_permission(self, request, obj=None):
        """Allow users to only delete their own mappings."""
        if obj is not None and not request.user.is_superuser:
            return obj.created_by == request.user
        return super().has_delete_permission(request, obj)
    
    def save_model(self, request, obj, form, change):
        """Set created_by to current user for new mappings."""
        if not change:  # New object
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Limit patient and doctor choices to user's own records."""
        if not request.user.is_superuser:
            if db_field.name == "patient":
                kwargs["queryset"] = Patient.objects.filter(
                    created_by=request.user, is_active=True
                )
            elif db_field.name == "doctor":
                kwargs["queryset"] = Doctor.objects.filter(
                    created_by=request.user, is_active=True
                )
        return super().formfield_for_foreignkey(db_field, request, **kwargs)
