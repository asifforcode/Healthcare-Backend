"""
Views for patient-doctor mapping management.
"""
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q
from healthcare_project.utils import success_response, error_response
from .models import PatientDoctorMapping
from patients.models import Patient
from doctors.models import Doctor
from .serializers import (
    PatientDoctorMappingSerializer,
    PatientDoctorMappingCreateSerializer,
    PatientDoctorMappingUpdateSerializer,
    PatientDoctorMappingListSerializer,
    DoctorsByPatientSerializer,
    PatientsByDoctorSerializer
)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_mapping(request):
    """
    Create a new patient-doctor mapping.
    Only authenticated users can create mappings.
    """
    try:
        serializer = PatientDoctorMappingCreateSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            # Set the created_by field to the current user
            mapping = serializer.save(created_by=request.user)
            
            response_data = PatientDoctorMappingSerializer(mapping).data
            
            return success_response(
                data=response_data,
                message="Patient-doctor mapping created successfully",
                status_code=status.HTTP_201_CREATED
            )
        
        return error_response(
            message="Failed to create mapping. Please check your input data.",
            details=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    except Exception as e:
        return error_response(
            message="An error occurred while creating the mapping",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def list_mappings(request):
    """
    List all patient-doctor mappings created by the authenticated user.
    Supports search and filtering.
    """
    try:
        # Get mappings created by the current user
        mappings = PatientDoctorMapping.objects.filter(created_by=request.user)
        
        # Search functionality
        search = request.GET.get('search', '').strip()
        if search:
            mappings = mappings.filter(
                Q(patient__first_name__icontains=search) |
                Q(patient__last_name__icontains=search) |
                Q(patient__patient_id__icontains=search) |
                Q(doctor__first_name__icontains=search) |
                Q(doctor__last_name__icontains=search) |
                Q(doctor__specialty__icontains=search) |
                Q(primary_condition__icontains=search)
            )
        
        # Filter by status
        mapping_status = request.GET.get('status')
        if mapping_status:
            mappings = mappings.filter(status=mapping_status)
        
        # Filter by relationship type
        relationship_type = request.GET.get('relationship_type')
        if relationship_type:
            mappings = mappings.filter(relationship_type=relationship_type)
        
        # Filter by priority
        priority = request.GET.get('priority')
        if priority:
            mappings = mappings.filter(priority=priority)
        
        # Filter by active status
        is_active = request.GET.get('is_active')
        if is_active is not None:
            is_active_bool = is_active.lower() in ['true', '1', 'yes']
            mappings = mappings.filter(is_active=is_active_bool)
        
        # Ordering
        ordering = request.GET.get('ordering', '-created_at')
        mappings = mappings.order_by(ordering)
        
        # Serialize the data
        serializer = PatientDoctorMappingListSerializer(mappings, many=True)
        
        return success_response(
            data={
                'mappings': serializer.data,
                'count': mappings.count()
            },
            message="Mappings retrieved successfully",
            status_code=status.HTTP_200_OK
        )
    
    except Exception as e:
        return error_response(
            message="An error occurred while retrieving mappings",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_doctors_by_patient(request, patient_id):
    """
    Get all doctors assigned to a specific patient.
    """
    try:
        # Verify the patient exists and belongs to the current user
        patient = get_object_or_404(
            Patient,
            id=patient_id,
            created_by=request.user,
            is_active=True
        )
        
        # Get all active mappings for this patient
        mappings = PatientDoctorMapping.objects.filter(
            patient=patient,
            is_active=True
        )
        
        # Filter by status if provided
        mapping_status = request.GET.get('status', 'active')
        if mapping_status:
            mappings = mappings.filter(status=mapping_status)
        
        serializer = DoctorsByPatientSerializer(mappings, many=True)
        
        return success_response(
            data={
                'patient': {
                    'id': patient.id,
                    'name': patient.full_name,
                    'patient_id': patient.patient_id
                },
                'doctors': serializer.data,
                'count': mappings.count()
            },
            message="Doctors for patient retrieved successfully",
            status_code=status.HTTP_200_OK
        )
    
    except Patient.DoesNotExist:
        return error_response(
            message="Patient not found or you don't have permission to access this patient",
            status_code=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return error_response(
            message="An error occurred while retrieving doctors for patient",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_patients_by_doctor(request, doctor_id):
    """
    Get all patients assigned to a specific doctor.
    """
    try:
        # Verify the doctor exists
        doctor = get_object_or_404(Doctor, id=doctor_id, is_active=True)
        
        # Get all active mappings for this doctor
        # Only show patients created by the current user
        mappings = PatientDoctorMapping.objects.filter(
            doctor=doctor,
            patient__created_by=request.user,
            is_active=True
        )
        
        # Filter by status if provided
        mapping_status = request.GET.get('status', 'active')
        if mapping_status:
            mappings = mappings.filter(status=mapping_status)
        
        serializer = PatientsByDoctorSerializer(mappings, many=True)
        
        return success_response(
            data={
                'doctor': {
                    'id': doctor.id,
                    'name': doctor.full_name,
                    'doctor_id': doctor.doctor_id,
                    'specialty': doctor.specialty
                },
                'patients': serializer.data,
                'count': mappings.count()
            },
            message="Patients for doctor retrieved successfully",
            status_code=status.HTTP_200_OK
        )
    
    except Doctor.DoesNotExist:
        return error_response(
            message="Doctor not found",
            status_code=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return error_response(
            message="An error occurred while retrieving patients for doctor",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_mapping_detail(request, mapping_id):
    """
    Get detailed information about a specific mapping.
    """
    try:
        mapping = get_object_or_404(
            PatientDoctorMapping,
            id=mapping_id,
            created_by=request.user
        )
        
        serializer = PatientDoctorMappingSerializer(mapping)
        
        return success_response(
            data=serializer.data,
            message="Mapping details retrieved successfully",
            status_code=status.HTTP_200_OK
        )
    
    except PatientDoctorMapping.DoesNotExist:
        return error_response(
            message="Mapping not found or you don't have permission to access this mapping",
            status_code=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return error_response(
            message="An error occurred while retrieving mapping details",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['PUT', 'PATCH'])
@permission_classes([permissions.IsAuthenticated])
def update_mapping(request, mapping_id):
    """
    Update mapping information.
    PUT for complete update, PATCH for partial update.
    """
    try:
        mapping = get_object_or_404(
            PatientDoctorMapping,
            id=mapping_id,
            created_by=request.user
        )
        
        partial = request.method == 'PATCH'
        serializer = PatientDoctorMappingUpdateSerializer(
            mapping,
            data=request.data,
            partial=partial,
            context={'request': request}
        )
        
        if serializer.is_valid():
            updated_mapping = serializer.save()
            
            response_data = PatientDoctorMappingSerializer(updated_mapping).data
            
            return success_response(
                data=response_data,
                message="Mapping updated successfully",
                status_code=status.HTTP_200_OK
            )
        
        return error_response(
            message="Failed to update mapping. Please check your input data.",
            details=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    except PatientDoctorMapping.DoesNotExist:
        return error_response(
            message="Mapping not found or you don't have permission to update this mapping",
            status_code=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return error_response(
            message="An error occurred while updating the mapping",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def delete_mapping(request, mapping_id):
    """
    Delete a mapping record.
    This performs a soft delete by setting is_active to False.
    """
    try:
        mapping = get_object_or_404(
            PatientDoctorMapping,
            id=mapping_id,
            created_by=request.user
        )
        
        # Soft delete by setting is_active to False
        mapping.is_active = False
        mapping.status = 'cancelled'
        mapping.save()
        
        return success_response(
            message="Patient-doctor mapping deleted successfully",
            status_code=status.HTTP_200_OK
        )
    
    except PatientDoctorMapping.DoesNotExist:
        return error_response(
            message="Mapping not found or you don't have permission to delete this mapping",
            status_code=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return error_response(
            message="An error occurred while deleting the mapping",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
