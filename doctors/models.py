"""
Doctor models for the healthcare management system.
"""
from django.db import models
from django.conf import settings
from django.core.validators import RegexValidator
from django.utils import timezone


class Doctor(models.Model):
    """
    Model representing a doctor in the healthcare system.
    """
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
        ('P', 'Prefer not to say'),
    ]
    
    TITLE_CHOICES = [
        ('Dr.', 'Doctor'),
        ('Prof.', 'Professor'),
        ('Mr.', 'Mister'),
        ('Ms.', 'Miss'),
        ('Mrs.', 'Missus'),
    ]
    
    # Basic Information
    doctor_id = models.CharField(
        max_length=20,
        unique=True,
        help_text="Unique doctor identification number"
    )
    title = models.CharField(
        max_length=10,
        choices=TITLE_CHOICES,
        default='Dr.',
        help_text="Doctor's title"
    )
    first_name = models.CharField(
        max_length=100,
        help_text="Doctor's first name"
    )
    last_name = models.CharField(
        max_length=100,
        help_text="Doctor's last name"
    )
    date_of_birth = models.DateField(
        help_text="Doctor's date of birth"
    )
    gender = models.CharField(
        max_length=1,
        choices=GENDER_CHOICES,
        help_text="Doctor's gender"
    )
    
    # Contact Information
    email = models.EmailField(
        unique=True,
        help_text="Doctor's professional email address"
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
    office_phone = models.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
            )
        ],
        blank=True,
        help_text="Office phone number"
    )
    address = models.TextField(
        help_text="Doctor's office/clinic address"
    )
    city = models.CharField(
        max_length=100,
        help_text="City where the doctor practices"
    )
    state = models.CharField(
        max_length=100,
        help_text="State or province where the doctor practices"
    )
    zip_code = models.CharField(
        max_length=10,
        help_text="Postal/ZIP code"
    )
    country = models.CharField(
        max_length=100,
        default='United States',
        help_text="Country where the doctor practices"
    )
    
    # Professional Information
    specialty = models.CharField(
        max_length=100,
        help_text="Doctor's medical specialty"
    )
    sub_specialty = models.CharField(
        max_length=100,
        blank=True,
        help_text="Doctor's sub-specialty (if any)"
    )
    medical_license_number = models.CharField(
        max_length=50,
        unique=True,
        help_text="Doctor's medical license number"
    )
    license_state = models.CharField(
        max_length=100,
        help_text="State where the license was issued"
    )
    license_expiry_date = models.DateField(
        help_text="Medical license expiry date"
    )
    board_certifications = models.TextField(
        blank=True,
        help_text="Board certifications held by the doctor"
    )
    
    # Education and Experience
    medical_school = models.CharField(
        max_length=200,
        help_text="Medical school attended"
    )
    graduation_year = models.PositiveIntegerField(
        help_text="Year of graduation from medical school"
    )
    residency = models.CharField(
        max_length=200,
        blank=True,
        help_text="Residency program details"
    )
    fellowship = models.CharField(
        max_length=200,
        blank=True,
        help_text="Fellowship program details"
    )
    years_of_experience = models.PositiveIntegerField(
        default=0,
        help_text="Years of medical practice experience"
    )
    
    # Hospital/Clinic Affiliations
    hospital_affiliations = models.TextField(
        blank=True,
        help_text="Hospitals or clinics the doctor is affiliated with"
    )
    current_position = models.CharField(
        max_length=100,
        blank=True,
        help_text="Current position or job title"
    )
    department = models.CharField(
        max_length=100,
        blank=True,
        help_text="Department or division"
    )
    
    # Practice Information
    consultation_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Standard consultation fee"
    )
    languages_spoken = models.CharField(
        max_length=200,
        default='English',
        help_text="Languages spoken by the doctor"
    )
    biography = models.TextField(
        blank=True,
        help_text="Professional biography and background"
    )
    
    # Availability
    consultation_hours = models.TextField(
        blank=True,
        help_text="Standard consultation hours"
    )
    is_available = models.BooleanField(
        default=True,
        help_text="Whether the doctor is currently available for new patients"
    )
    accepts_insurance = models.BooleanField(
        default=True,
        help_text="Whether the doctor accepts insurance"
    )
    
    # System Fields
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_doctors',
        help_text="User who created this doctor record"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this doctor record is active"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When this doctor record was created"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="When this doctor record was last updated"
    )
    
    class Meta:
        db_table = 'doctors'
        verbose_name = 'Doctor'
        verbose_name_plural = 'Doctors'
        ordering = ['last_name', 'first_name']
        indexes = [
            models.Index(fields=['doctor_id']),
            models.Index(fields=['last_name', 'first_name']),
            models.Index(fields=['specialty']),
            models.Index(fields=['medical_license_number']),
        ]
    
    def __str__(self):
        return f"{self.title} {self.first_name} {self.last_name} - {self.specialty}"
    
    @property
    def full_name(self):
        """Return the doctor's full name with title."""
        return f"{self.title} {self.first_name} {self.last_name}".strip()
    
    @property
    def age(self):
        """Calculate and return the doctor's age."""
        from datetime import date
        today = date.today()
        birth_date = self.date_of_birth
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        return age
    
    @property
    def is_license_valid(self):
        """Check if the medical license is still valid."""
        from datetime import date
        return self.license_expiry_date > date.today()
    
    def save(self, *args, **kwargs):
        """Override save to generate doctor ID if not provided."""
        if not self.doctor_id:
            # Generate a unique doctor ID
            import uuid
            self.doctor_id = f"DOC-{str(uuid.uuid4())[:8].upper()}"
            
            # Ensure uniqueness
            while Doctor.objects.filter(doctor_id=self.doctor_id).exists():
                self.doctor_id = f"DOC-{str(uuid.uuid4())[:8].upper()}"
        
        super().save(*args, **kwargs)
