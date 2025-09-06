"""
Custom user model and authentication models for healthcare system.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator


class User(AbstractUser):
    """
    Extended user model with additional healthcare-specific fields.
    """
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('doctor', 'Doctor'),
        ('nurse', 'Nurse'),
        ('patient', 'Patient'),
        ('staff', 'Staff Member'),
    ]
    
    email = models.EmailField(
        unique=True, 
        help_text="Email address for user authentication"
    )
    first_name = models.CharField(
        max_length=150, 
        help_text="User's first name"
    )
    last_name = models.CharField(
        max_length=150, 
        help_text="User's last name"
    )
    phone_number = models.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
            )
        ],
        blank=True,
        null=True,
        help_text="Contact phone number"
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='staff',
        help_text="User's role in the healthcare system"
    )
    is_verified = models.BooleanField(
        default=False,
        help_text="Whether the user's email has been verified"
    )
    profile_picture = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="User's profile picture URL"
    )
    date_of_birth = models.DateField(
        blank=True,
        null=True,
        help_text="User's date of birth"
    )
    address = models.TextField(
        blank=True,
        help_text="User's address"
    )
    emergency_contact_name = models.CharField(
        max_length=255,
        blank=True,
        help_text="Emergency contact person's name"
    )
    emergency_contact_phone = models.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
            )
        ],
        blank=True,
        help_text="Emergency contact phone number"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When the user account was created"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="When the user account was last updated"
    )
    
    # Use email as the username field
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']
    
    class Meta:
        db_table = 'auth_user'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"
    
    @property
    def full_name(self):
        """Return the user's full name."""
        return f"{self.first_name} {self.last_name}".strip()
    
    def get_display_role(self):
        """Return the display name for the user's role."""
        return dict(self.ROLE_CHOICES).get(self.role, self.role)
