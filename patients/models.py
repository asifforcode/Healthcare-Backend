"""
Patient models for the healthcare management system.
"""
from django.db import models
from django.conf import settings
from django.core.validators import RegexValidator
from django.utils import timezone


class Patient(models.Model):
    """
    Model representing a patient in the healthcare system.
    """
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
        ('P', 'Prefer not to say'),
    ]
    
    BLOOD_TYPE_CHOICES = [
        ('A+', 'A Positive'),
        ('A-', 'A Negative'),
        ('B+', 'B Positive'),
        ('B-', 'B Negative'),
        ('AB+', 'AB Positive'),
        ('AB-', 'AB Negative'),
        ('O+', 'O Positive'),
        ('O-', 'O Negative'),
        ('Unknown', 'Unknown'),
    ]
    
    MARITAL_STATUS_CHOICES = [
        ('single', 'Single'),
        ('married', 'Married'),
        ('divorced', 'Divorced'),
        ('widowed', 'Widowed'),
        ('separated', 'Separated'),
    ]
    
    # Basic Information
    patient_id = models.CharField(
        max_length=20,
        unique=True,
        help_text="Unique patient identification number"
    )
    first_name = models.CharField(
        max_length=100,
        help_text="Patient's first name"
    )
    last_name = models.CharField(
        max_length=100,
        help_text="Patient's last name"
    )
    date_of_birth = models.DateField(
        help_text="Patient's date of birth"
    )
    gender = models.CharField(
        max_length=1,
        choices=GENDER_CHOICES,
        help_text="Patient's gender"
    )
    
    # Contact Information
    email = models.EmailField(
        blank=True,
        null=True,
        help_text="Patient's email address"
    )
    phone_number = models.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
            )
        ],
        help_text="Primary contact phone number"
    )
    address = models.TextField(
        help_text="Patient's residential address"
    )
    city = models.CharField(
        max_length=100,
        help_text="City of residence"
    )
    state = models.CharField(
        max_length=100,
        help_text="State or province of residence"
    )
    zip_code = models.CharField(
        max_length=10,
        help_text="Postal/ZIP code"
    )
    country = models.CharField(
        max_length=100,
        default='United States',
        help_text="Country of residence"
    )
    
    # Medical Information
    blood_type = models.CharField(
        max_length=10,
        choices=BLOOD_TYPE_CHOICES,
        default='Unknown',
        help_text="Patient's blood type"
    )
    weight = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Patient's weight in kg"
    )
    height = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Patient's height in cm"
    )
    allergies = models.TextField(
        blank=True,
        help_text="Known allergies and medical conditions"
    )
    medical_history = models.TextField(
        blank=True,
        help_text="Patient's medical history and past conditions"
    )
    current_medications = models.TextField(
        blank=True,
        help_text="Current medications being taken"
    )
    
    # Personal Information
    marital_status = models.CharField(
        max_length=10,
        choices=MARITAL_STATUS_CHOICES,
        blank=True,
        help_text="Patient's marital status"
    )
    occupation = models.CharField(
        max_length=100,
        blank=True,
        help_text="Patient's occupation"
    )
    
    # Emergency Contact
    emergency_contact_name = models.CharField(
        max_length=200,
        help_text="Emergency contact person's full name"
    )
    emergency_contact_relationship = models.CharField(
        max_length=50,
        help_text="Relationship to patient"
    )
    emergency_contact_phone = models.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
            )
        ],
        help_text="Emergency contact phone number"
    )
    
    # Insurance Information
    insurance_provider = models.CharField(
        max_length=100,
        blank=True,
        help_text="Insurance company name"
    )
    insurance_policy_number = models.CharField(
        max_length=50,
        blank=True,
        help_text="Insurance policy number"
    )
    
    # System Fields
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_patients',
        help_text="User who created this patient record"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this patient record is active"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When this patient record was created"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="When this patient record was last updated"
    )
    
    class Meta:
        db_table = 'patients'
        verbose_name = 'Patient'
        verbose_name_plural = 'Patients'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['patient_id']),
            models.Index(fields=['last_name', 'first_name']),
            models.Index(fields=['created_by']),
        ]
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.patient_id})"
    
    @property
    def full_name(self):
        """Return the patient's full name."""
        return f"{self.first_name} {self.last_name}".strip()
    
    @property
    def age(self):
        """Calculate and return the patient's age."""
        from datetime import date
        today = date.today()
        birth_date = self.date_of_birth
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        return age
    
    def save(self, *args, **kwargs):
        """Override save to generate patient ID if not provided."""
        if not self.patient_id:
            # Generate a unique patient ID
            import uuid
            self.patient_id = f"PAT-{str(uuid.uuid4())[:8].upper()}"
            
            # Ensure uniqueness
            while Patient.objects.filter(patient_id=self.patient_id).exists():
                self.patient_id = f"PAT-{str(uuid.uuid4())[:8].upper()}"
        
        super().save(*args, **kwargs)
