"""
Serializers for patient management.
"""
from rest_framework import serializers
from django.core.validators import RegexValidator
from .models import Patient


class PatientSerializer(serializers.ModelSerializer):
    """
    Serializer for patient data with comprehensive validation.
    """
    full_name = serializers.ReadOnlyField()
    age = serializers.ReadOnlyField()
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    
    class Meta:
        model = Patient
        fields = [
            'id', 'patient_id', 'first_name', 'last_name', 'full_name',
            'date_of_birth', 'age', 'gender', 'email', 'phone_number',
            'address', 'city', 'state', 'zip_code', 'country',
            'blood_type', 'weight', 'height', 'allergies', 'medical_history',
            'current_medications', 'marital_status', 'occupation',
            'emergency_contact_name', 'emergency_contact_relationship',
            'emergency_contact_phone', 'insurance_provider', 'insurance_policy_number',
            'created_by', 'created_by_name', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'patient_id', 'created_by', 'created_at', 'updated_at']
    
    def validate_phone_number(self, value):
        """Validate phone number format."""
        if value:
            validator = RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
            )
            validator(value)
        return value
    
    def validate_emergency_contact_phone(self, value):
        """Validate emergency contact phone number format."""
        if value:
            validator = RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
            )
            validator(value)
        return value
    
    def validate_email(self, value):
        """Validate email format."""
        if value:
            import re
            pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(pattern, value):
                raise serializers.ValidationError("Enter a valid email address.")
        return value
    
    def validate_date_of_birth(self, value):
        """Validate date of birth is not in the future."""
        from datetime import date
        if value > date.today():
            raise serializers.ValidationError("Date of birth cannot be in the future.")
        return value
    
    def validate_weight(self, value):
        """Validate weight is reasonable."""
        if value is not None and (value < 0.5 or value > 1000):
            raise serializers.ValidationError("Weight must be between 0.5 and 1000 kg.")
        return value
    
    def validate_height(self, value):
        """Validate height is reasonable."""
        if value is not None and (value < 30 or value > 300):
            raise serializers.ValidationError("Height must be between 30 and 300 cm.")
        return value


class PatientCreateSerializer(PatientSerializer):
    """
    Serializer for creating new patients with required fields validation.
    """
    class Meta(PatientSerializer.Meta):
        extra_kwargs = {
            'first_name': {'required': True},
            'last_name': {'required': True},
            'date_of_birth': {'required': True},
            'gender': {'required': True},
            'phone_number': {'required': True},
            'address': {'required': True},
            'city': {'required': True},
            'state': {'required': True},
            'zip_code': {'required': True},
            'emergency_contact_name': {'required': True},
            'emergency_contact_relationship': {'required': True},
            'emergency_contact_phone': {'required': True},
        }


class PatientUpdateSerializer(PatientSerializer):
    """
    Serializer for updating existing patients (all fields optional).
    """
    class Meta(PatientSerializer.Meta):
        pass


class PatientListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for patient list views.
    """
    full_name = serializers.ReadOnlyField()
    age = serializers.ReadOnlyField()
    
    class Meta:
        model = Patient
        fields = [
            'id', 'patient_id', 'first_name', 'last_name', 'full_name',
            'age', 'gender', 'phone_number', 'city', 'state',
            'blood_type', 'is_active', 'created_at'
        ]
