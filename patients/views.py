"""
Views for patient management operations.
"""
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q
from healthcare_project.utils import success_response, error_response
from .models import Patient
from .serializers import (
    PatientSerializer,
    PatientCreateSerializer,
    PatientUpdateSerializer,
    PatientListSerializer
)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_patient(request):
    """
    Create a new patient record.
    Only authenticated users can create patients.
    """
    try:
        serializer = PatientCreateSerializer(data=request.data)
        
        if serializer.is_valid():
            # Set the created_by field to the current user
            patient = serializer.save(created_by=request.user)
            
            response_data = PatientSerializer(patient).data
            
            return success_response(
                data=response_data,
                message="Patient created successfully",
                status_code=status.HTTP_201_CREATED
            )
        
        return error_response(
            message="Failed to create patient. Please check your input data.",
            details=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    except Exception as e:
        return error_response(
            message="An error occurred while creating the patient",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def list_patients(request):
    """
    List all patients created by the authenticated user.
    Supports search and filtering.
    """
    try:
        # Get patients created by the current user
        patients = Patient.objects.filter(created_by=request.user)
        
        # Search functionality
        search = request.GET.get('search', '').strip()
        if search:
            patients = patients.filter(
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(patient_id__icontains=search) |
                Q(phone_number__icontains=search) |
                Q(email__icontains=search)
            )
        
        # Filter by active status
        is_active = request.GET.get('is_active')
        if is_active is not None:
            is_active_bool = is_active.lower() in ['true', '1', 'yes']
            patients = patients.filter(is_active=is_active_bool)
        
        # Filter by gender
        gender = request.GET.get('gender')
        if gender:
            patients = patients.filter(gender=gender.upper())
        
        # Filter by blood type
        blood_type = request.GET.get('blood_type')
        if blood_type:
            patients = patients.filter(blood_type=blood_type)
        
        # Ordering
        ordering = request.GET.get('ordering', '-created_at')
        patients = patients.order_by(ordering)
        
        # Serialize the data
        serializer = PatientListSerializer(patients, many=True)
        
        return success_response(
            data={
                'patients': serializer.data,
                'count': patients.count()
            },
            message="Patients retrieved successfully",
            status_code=status.HTTP_200_OK
        )
    
    except Exception as e:
        return error_response(
            message="An error occurred while retrieving patients",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_patient_detail(request, patient_id):
    """
    Get detailed information about a specific patient.
    """
    try:
        patient = get_object_or_404(
            Patient,
            id=patient_id,
            created_by=request.user
        )
        
        serializer = PatientSerializer(patient)
        
        return success_response(
            data=serializer.data,
            message="Patient details retrieved successfully",
            status_code=status.HTTP_200_OK
        )
    
    except Patient.DoesNotExist:
        return error_response(
            message="Patient not found or you don't have permission to access this patient",
            status_code=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return error_response(
            message="An error occurred while retrieving patient details",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['PUT', 'PATCH'])
@permission_classes([permissions.IsAuthenticated])
def update_patient(request, patient_id):
    """
    Update patient information.
    PUT for complete update, PATCH for partial update.
    """
    try:
        patient = get_object_or_404(
            Patient,
            id=patient_id,
            created_by=request.user
        )
        
        partial = request.method == 'PATCH'
        serializer = PatientUpdateSerializer(
            patient,
            data=request.data,
            partial=partial
        )
        
        if serializer.is_valid():
            updated_patient = serializer.save()
            
            response_data = PatientSerializer(updated_patient).data
            
            return success_response(
                data=response_data,
                message="Patient updated successfully",
                status_code=status.HTTP_200_OK
            )
        
        return error_response(
            message="Failed to update patient. Please check your input data.",
            details=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    except Patient.DoesNotExist:
        return error_response(
            message="Patient not found or you don't have permission to update this patient",
            status_code=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return error_response(
            message="An error occurred while updating the patient",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def delete_patient(request, patient_id):
    """
    Delete a patient record.
    This performs a soft delete by setting is_active to False.
    """
    try:
        patient = get_object_or_404(
            Patient,
            id=patient_id,
            created_by=request.user
        )
        
        # Soft delete by setting is_active to False
        patient.is_active = False
        patient.save()
        
        return success_response(
            message="Patient record deleted successfully",
            status_code=status.HTTP_200_OK
        )
    
    except Patient.DoesNotExist:
        return error_response(
            message="Patient not found or you don't have permission to delete this patient",
            status_code=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return error_response(
            message="An error occurred while deleting the patient",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def restore_patient(request, patient_id):
    """
    Restore a soft-deleted patient record.
    """
    try:
        patient = get_object_or_404(
            Patient,
            id=patient_id,
            created_by=request.user,
            is_active=False
        )
        
        patient.is_active = True
        patient.save()
        
        response_data = PatientSerializer(patient).data
        
        return success_response(
            data=response_data,
            message="Patient record restored successfully",
            status_code=status.HTTP_200_OK
        )
    
    except Patient.DoesNotExist:
        return error_response(
            message="Patient not found, already active, or you don't have permission to restore this patient",
            status_code=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return error_response(
            message="An error occurred while restoring the patient",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
