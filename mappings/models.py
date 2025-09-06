"""
Models for patient-doctor mapping and relationships.
"""
from django.db import models
from django.conf import settings
from patients.models import Patient
from doctors.models import Doctor


class PatientDoctorMapping(models.Model):
    """
    Model representing the relationship between patients and doctors.
    """
    RELATIONSHIP_TYPE_CHOICES = [
        ('primary', 'Primary Care Physician'),
        ('specialist', 'Specialist'),
        ('consultant', 'Consultant'),
        ('emergency', 'Emergency Care'),
        ('follow_up', 'Follow-up Care'),
        ('second_opinion', 'Second Opinion'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low Priority'),
        ('normal', 'Normal Priority'),
        ('high', 'High Priority'),
        ('urgent', 'Urgent'),
    ]
    
    # Relationship Information
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='doctor_mappings',
        help_text="Patient in the relationship"
    )
    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='patient_mappings',
        help_text="Doctor in the relationship"
    )
    relationship_type = models.CharField(
        max_length=20,
        choices=RELATIONSHIP_TYPE_CHOICES,
        default='primary',
        help_text="Type of doctor-patient relationship"
    )
    
    # Status and Priority
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active',
        help_text="Current status of the relationship"
    )
    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='normal',
        help_text="Priority level of care"
    )
    
    # Date Information
    start_date = models.DateField(
        help_text="When the doctor-patient relationship started"
    )
    end_date = models.DateField(
        blank=True,
        null=True,
        help_text="When the relationship ended (if applicable)"
    )
    
    # Medical Information
    primary_condition = models.CharField(
        max_length=200,
        blank=True,
        help_text="Primary medical condition being treated"
    )
    treatment_plan = models.TextField(
        blank=True,
        help_text="Treatment plan or care instructions"
    )
    notes = models.TextField(
        blank=True,
        help_text="Additional notes about the relationship"
    )
    
    # Appointment Information
    next_appointment_date = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Next scheduled appointment"
    )
    last_visit_date = models.DateField(
        blank=True,
        null=True,
        help_text="Date of last visit"
    )
    
    # System Fields
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_mappings',
        help_text="User who created this mapping"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this mapping is active"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When this mapping was created"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="When this mapping was last updated"
    )
    
    class Meta:
        db_table = 'patient_doctor_mappings'
        verbose_name = 'Patient-Doctor Mapping'
        verbose_name_plural = 'Patient-Doctor Mappings'
        ordering = ['-created_at']
        unique_together = ['patient', 'doctor', 'relationship_type']
        indexes = [
            models.Index(fields=['patient', 'doctor']),
            models.Index(fields=['relationship_type']),
            models.Index(fields=['status']),
            models.Index(fields=['start_date']),
        ]
    
    def __str__(self):
        return f"{self.patient.full_name} → {self.doctor.full_name} ({self.relationship_type})"
    
    def clean(self):
        """Validate the mapping data."""
        from django.core.exceptions import ValidationError
        
        # Ensure end_date is after start_date
        if self.end_date and self.start_date and self.end_date <= self.start_date:
            raise ValidationError("End date must be after start date.")
        
        # Ensure next_appointment_date is in the future if provided
        if self.next_appointment_date:
            from datetime import datetime
            from django.utils import timezone
            if self.next_appointment_date <= timezone.now():
                raise ValidationError("Next appointment date must be in the future.")
    
    def save(self, *args, **kwargs):
        """Override save to perform validation."""
        self.clean()
        super().save(*args, **kwargs)
    
    @property
    def is_relationship_active(self):
        """Check if the relationship is currently active."""
        from datetime import date
        return (
            self.status == 'active' and 
            self.is_active and
            (self.end_date is None or self.end_date > date.today())
        )
    
    @property
    def relationship_duration(self):
        """Calculate the duration of the relationship in days."""
        from datetime import date
        end_date = self.end_date or date.today()
        return (end_date - self.start_date).days
