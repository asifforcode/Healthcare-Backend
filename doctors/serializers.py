"""
Serializers for doctor management.
"""
from rest_framework import serializers
from django.core.validators import RegexValidator
from datetime import date
from .models import Doctor


class DoctorSerializer(serializers.ModelSerializer):
    """
    Comprehensive serializer for doctor data with validation.
    """
    full_name = serializers.ReadOnlyField()
    age = serializers.ReadOnlyField()
    is_license_valid = serializers.ReadOnlyField()
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    
    class Meta:
        model = Doctor
        fields = [
            'id', 'doctor_id', 'title', 'first_name', 'last_name', 'full_name',
            'date_of_birth', 'age', 'gender', 'email', 'phone_number', 'office_phone',
            'address', 'city', 'state', 'zip_code', 'country', 'specialty', 'sub_specialty',
            'medical_license_number', 'license_state', 'license_expiry_date', 'is_license_valid',
            'board_certifications', 'medical_school', 'graduation_year', 'residency',
            'fellowship', 'years_of_experience', 'hospital_affiliations', 'current_position',
            'department', 'consultation_fee', 'languages_spoken', 'biography',
            'consultation_hours', 'is_available', 'accepts_insurance', 'created_by',
            'created_by_name', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'doctor_id', 'created_by', 'created_at', 'updated_at']
    
    def validate_phone_number(self, value):
        """Validate phone number format."""
        if value:
            validator = RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
            )
            validator(value)
        return value
    
    def validate_office_phone(self, value):
        """Validate office phone number format."""
        if value:
            validator = RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
            )
            validator(value)
        return value
    
    def validate_email(self, value):
        """Validate email format and uniqueness."""
        if value:
            import re
            pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(pattern, value):
                raise serializers.ValidationError("Enter a valid email address.")
        return value
    
    def validate_date_of_birth(self, value):
        """Validate date of birth is not in the future and doctor is of reasonable age."""
        if value > date.today():
            raise serializers.ValidationError("Date of birth cannot be in the future.")
        
        # Check if doctor is at least 24 years old (minimum age to be a practicing doctor)
        age = date.today().year - value.year - ((date.today().month, date.today().day) < (value.month, value.day))
        if age < 24:
            raise serializers.ValidationError("Doctor must be at least 24 years old.")
        
        return value
    
    def validate_graduation_year(self, value):
        """Validate graduation year is reasonable."""
        current_year = date.today().year
        if value > current_year:
            raise serializers.ValidationError("Graduation year cannot be in the future.")
        if value < 1950:
            raise serializers.ValidationError("Graduation year seems too old.")
        return value
    
    def validate_license_expiry_date(self, value):
        """Validate license expiry date is in the future."""
        if value <= date.today():
            raise serializers.ValidationError("License expiry date must be in the future.")
        return value
    
    def validate_consultation_fee(self, value):
        """Validate consultation fee is reasonable."""
        if value is not None and (value < 0 or value > 10000):
            raise serializers.ValidationError("Consultation fee must be between 0 and 10000.")
        return value
    
    def validate_years_of_experience(self, value):
        """Validate years of experience is reasonable."""
        if value < 0 or value > 60:
            raise serializers.ValidationError("Years of experience must be between 0 and 60.")
        return value


class DoctorCreateSerializer(DoctorSerializer):
    """
    Serializer for creating new doctors with required fields validation.
    """
    class Meta(DoctorSerializer.Meta):
        extra_kwargs = {
            'first_name': {'required': True},
            'last_name': {'required': True},
            'date_of_birth': {'required': True},
            'gender': {'required': True},
            'email': {'required': True},
            'phone_number': {'required': True},
            'address': {'required': True},
            'city': {'required': True},
            'state': {'required': True},
            'zip_code': {'required': True},
            'specialty': {'required': True},
            'medical_license_number': {'required': True},
            'license_state': {'required': True},
            'license_expiry_date': {'required': True},
            'medical_school': {'required': True},
            'graduation_year': {'required': True},
        }


class DoctorUpdateSerializer(DoctorSerializer):
    """
    Serializer for updating existing doctors (all fields optional).
    """
    class Meta(DoctorSerializer.Meta):
        pass


class DoctorListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for doctor list views.
    """
    full_name = serializers.ReadOnlyField()
    age = serializers.ReadOnlyField()
    is_license_valid = serializers.ReadOnlyField()
    
    class Meta:
        model = Doctor
        fields = [
            'id', 'doctor_id', 'title', 'first_name', 'last_name', 'full_name',
            'specialty', 'sub_specialty', 'phone_number', 'email', 'city', 'state',
            'years_of_experience', 'consultation_fee', 'is_available', 'is_license_valid',
            'is_active', 'created_at'
        ]


class DoctorPublicSerializer(serializers.ModelSerializer):
    """
    Public serializer for doctor information (limited fields for public view).
    """
    full_name = serializers.ReadOnlyField()
    
    class Meta:
        model = Doctor
        fields = [
            'id', 'doctor_id', 'title', 'first_name', 'last_name', 'full_name',
            'specialty', 'sub_specialty', 'city', 'state', 'years_of_experience',
            'consultation_fee', 'languages_spoken', 'biography', 'consultation_hours',
            'is_available', 'accepts_insurance'
        ]
