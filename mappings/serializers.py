"""
Serializers for patient-doctor mapping management.
"""
from rest_framework import serializers
from datetime import date, datetime
from django.utils import timezone
from .models import PatientDoctorMapping
from patients.models import Patient
from doctors.models import Doctor
from patients.serializers import PatientListSerializer
from doctors.serializers import DoctorListSerializer


class PatientDoctorMappingSerializer(serializers.ModelSerializer):
    """
    Comprehensive serializer for patient-doctor mapping data.
    """
    patient_details = PatientListSerializer(source='patient', read_only=True)
    doctor_details = DoctorListSerializer(source='doctor', read_only=True)
    is_relationship_active = serializers.ReadOnlyField()
    relationship_duration = serializers.ReadOnlyField()
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    
    class Meta:
        model = PatientDoctorMapping
        fields = [
            'id', 'patient', 'patient_details', 'doctor', 'doctor_details',
            'relationship_type', 'status', 'priority', 'start_date', 'end_date',
            'primary_condition', 'treatment_plan', 'notes', 'next_appointment_date',
            'last_visit_date', 'is_relationship_active', 'relationship_duration',
            'created_by', 'created_by_name', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
    
    def validate_patient(self, value):
        """Validate that the patient exists and is active."""
        if not value.is_active:
            raise serializers.ValidationError("Cannot assign an inactive patient.")
        
        # Ensure the current user has access to this patient
        request = self.context.get('request')
        if request and value.created_by != request.user:
            raise serializers.ValidationError("You can only assign your own patients.")
        
        return value
    
    def validate_doctor(self, value):
        """Validate that the doctor exists and is active."""
        if not value.is_active:
            raise serializers.ValidationError("Cannot assign an inactive doctor.")
        
        if not value.is_available:
            raise serializers.ValidationError("This doctor is not currently available for new patients.")
        
        return value
    
    def validate_start_date(self, value):
        """Validate start date is not in the future."""
        if value > date.today():
            raise serializers.ValidationError("Start date cannot be in the future.")
        return value
    
    def validate_end_date(self, value):
        """Validate end date if provided."""
        if value and value <= date.today():
            raise serializers.ValidationError("End date must be in the future if provided.")
        return value
    
    def validate_next_appointment_date(self, value):
        """Validate next appointment date if provided."""
        if value and value <= timezone.now():
            raise serializers.ValidationError("Next appointment date must be in the future.")
        return value
    
    def validate(self, attrs):
        """Cross-field validation."""
        # Validate end_date is after start_date
        start_date = attrs.get('start_date')
        end_date = attrs.get('end_date')
        
        if end_date and start_date and end_date <= start_date:
            raise serializers.ValidationError({
                'end_date': "End date must be after start date."
            })
        
        # Check for duplicate active mappings
        patient = attrs.get('patient')
        doctor = attrs.get('doctor')
        relationship_type = attrs.get('relationship_type')
        
        if patient and doctor and relationship_type:
            existing_mapping = PatientDoctorMapping.objects.filter(
                patient=patient,
                doctor=doctor,
                relationship_type=relationship_type,
                status='active',
                is_active=True
            ).exclude(id=self.instance.id if self.instance else None)
            
            if existing_mapping.exists():
                raise serializers.ValidationError(
                    "An active mapping with this patient, doctor, and relationship type already exists."
                )
        
        return attrs


class PatientDoctorMappingCreateSerializer(PatientDoctorMappingSerializer):
    """
    Serializer for creating new patient-doctor mappings with required fields validation.
    """
    class Meta(PatientDoctorMappingSerializer.Meta):
        extra_kwargs = {
            'patient': {'required': True},
            'doctor': {'required': True},
            'relationship_type': {'required': True},
            'start_date': {'required': True},
        }


class PatientDoctorMappingUpdateSerializer(PatientDoctorMappingSerializer):
    """
    Serializer for updating existing mappings (all fields optional).
    """
    class Meta(PatientDoctorMappingSerializer.Meta):
        pass


class PatientDoctorMappingListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for mapping list views.
    """
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    doctor_name = serializers.CharField(source='doctor.full_name', read_only=True)
    patient_id = serializers.CharField(source='patient.patient_id', read_only=True)
    doctor_id = serializers.CharField(source='doctor.doctor_id', read_only=True)
    doctor_specialty = serializers.CharField(source='doctor.specialty', read_only=True)
    is_relationship_active = serializers.ReadOnlyField()
    
    class Meta:
        model = PatientDoctorMapping
        fields = [
            'id', 'patient', 'patient_name', 'patient_id', 'doctor', 'doctor_name',
            'doctor_id', 'doctor_specialty', 'relationship_type', 'status',
            'priority', 'start_date', 'end_date', 'primary_condition',
            'next_appointment_date', 'is_relationship_active', 'created_at'
        ]


class DoctorsByPatientSerializer(serializers.ModelSerializer):
    """
    Serializer to show doctors assigned to a specific patient.
    """
    doctor_details = DoctorListSerializer(source='doctor', read_only=True)
    
    class Meta:
        model = PatientDoctorMapping
        fields = [
            'id', 'doctor', 'doctor_details', 'relationship_type', 'status',
            'priority', 'start_date', 'end_date', 'primary_condition',
            'treatment_plan', 'next_appointment_date', 'last_visit_date',
            'created_at'
        ]


class PatientsByDoctorSerializer(serializers.ModelSerializer):
    """
    Serializer to show patients assigned to a specific doctor.
    """
    patient_details = PatientListSerializer(source='patient', read_only=True)
    
    class Meta:
        model = PatientDoctorMapping
        fields = [
            'id', 'patient', 'patient_details', 'relationship_type', 'status',
            'priority', 'start_date', 'end_date', 'primary_condition',
            'treatment_plan', 'next_appointment_date', 'last_visit_date',
            'created_at'
        ]
