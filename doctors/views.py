"""
Views for doctor management operations.
"""
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q
from healthcare_project.utils import success_response, error_response
from .models import Doctor
from .serializers import (
    DoctorSerializer,
    DoctorCreateSerializer,
    DoctorUpdateSerializer,
    DoctorListSerializer,
    DoctorPublicSerializer
)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_doctor(request):
    """
    Create a new doctor record.
    Only authenticated users can create doctors.
    """
    try:
        serializer = DoctorCreateSerializer(data=request.data)
        
        if serializer.is_valid():
            # Set the created_by field to the current user
            doctor = serializer.save(created_by=request.user)
            
            response_data = DoctorSerializer(doctor).data
            
            return success_response(
                data=response_data,
                message="Doctor created successfully",
                status_code=status.HTTP_201_CREATED
            )
        
        return error_response(
            message="Failed to create doctor. Please check your input data.",
            details=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    except Exception as e:
        return error_response(
            message="An error occurred while creating the doctor",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def list_doctors(request):
    """
    List all doctors.
    Supports search and filtering.
    """
    try:
        # Get all active doctors
        doctors = Doctor.objects.filter(is_active=True)
        
        # Search functionality
        search = request.GET.get('search', '').strip()
        if search:
            doctors = doctors.filter(
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(doctor_id__icontains=search) |
                Q(specialty__icontains=search) |
                Q(sub_specialty__icontains=search) |
                Q(medical_license_number__icontains=search)
            )
        
        # Filter by specialty
        specialty = request.GET.get('specialty')
        if specialty:
            doctors = doctors.filter(specialty__icontains=specialty)
        
        # Filter by availability
        is_available = request.GET.get('is_available')
        if is_available is not None:
            is_available_bool = is_available.lower() in ['true', '1', 'yes']
            doctors = doctors.filter(is_available=is_available_bool)
        
        # Filter by location
        city = request.GET.get('city')
        if city:
            doctors = doctors.filter(city__icontains=city)
        
        state = request.GET.get('state')
        if state:
            doctors = doctors.filter(state__icontains=state)
        
        # Filter by insurance acceptance
        accepts_insurance = request.GET.get('accepts_insurance')
        if accepts_insurance is not None:
            accepts_insurance_bool = accepts_insurance.lower() in ['true', '1', 'yes']
            doctors = doctors.filter(accepts_insurance=accepts_insurance_bool)
        
        # Ordering
        ordering = request.GET.get('ordering', 'last_name')
        doctors = doctors.order_by(ordering)
        
        # Serialize the data
        serializer = DoctorListSerializer(doctors, many=True)
        
        return success_response(
            data={
                'doctors': serializer.data,
                'count': doctors.count()
            },
            message="Doctors retrieved successfully",
            status_code=status.HTTP_200_OK
        )
    
    except Exception as e:
        return error_response(
            message="An error occurred while retrieving doctors",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_doctor_detail(request, doctor_id):
    """
    Get detailed information about a specific doctor.
    """
    try:
        doctor = get_object_or_404(Doctor, id=doctor_id, is_active=True)
        
        serializer = DoctorSerializer(doctor)
        
        return success_response(
            data=serializer.data,
            message="Doctor details retrieved successfully",
            status_code=status.HTTP_200_OK
        )
    
    except Doctor.DoesNotExist:
        return error_response(
            message="Doctor not found or not available",
            status_code=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return error_response(
            message="An error occurred while retrieving doctor details",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['PUT', 'PATCH'])
@permission_classes([permissions.IsAuthenticated])
def update_doctor(request, doctor_id):
    """
    Update doctor information.
    PUT for complete update, PATCH for partial update.
    Only the user who created the doctor can update it.
    """
    try:
        doctor = get_object_or_404(
            Doctor,
            id=doctor_id,
            created_by=request.user,
            is_active=True
        )
        
        partial = request.method == 'PATCH'
        serializer = DoctorUpdateSerializer(
            doctor,
            data=request.data,
            partial=partial
        )
        
        if serializer.is_valid():
            updated_doctor = serializer.save()
            
            response_data = DoctorSerializer(updated_doctor).data
            
            return success_response(
                data=response_data,
                message="Doctor updated successfully",
                status_code=status.HTTP_200_OK
            )
        
        return error_response(
            message="Failed to update doctor. Please check your input data.",
            details=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    except Doctor.DoesNotExist:
        return error_response(
            message="Doctor not found or you don't have permission to update this doctor",
            status_code=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return error_response(
            message="An error occurred while updating the doctor",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def delete_doctor(request, doctor_id):
    """
    Delete a doctor record.
    This performs a soft delete by setting is_active to False.
    Only the user who created the doctor can delete it.
    """
    try:
        doctor = get_object_or_404(
            Doctor,
            id=doctor_id,
            created_by=request.user,
            is_active=True
        )
        
        # Soft delete by setting is_active to False
        doctor.is_active = False
        doctor.save()
        
        return success_response(
            message="Doctor record deleted successfully",
            status_code=status.HTTP_200_OK
        )
    
    except Doctor.DoesNotExist:
        return error_response(
            message="Doctor not found or you don't have permission to delete this doctor",
            status_code=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return error_response(
            message="An error occurred while deleting the doctor",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def public_doctor_list(request):
    """
    Public endpoint to list doctors with limited information.
    Does not require authentication.
    """
    try:
        doctors = Doctor.objects.filter(is_active=True, is_available=True)
        
        # Search by specialty or location
        search = request.GET.get('search', '').strip()
        if search:
            doctors = doctors.filter(
                Q(specialty__icontains=search) |
                Q(sub_specialty__icontains=search) |
                Q(city__icontains=search) |
                Q(state__icontains=search)
            )
        
        # Filter by specialty
        specialty = request.GET.get('specialty')
        if specialty:
            doctors = doctors.filter(specialty__icontains=specialty)
        
        # Ordering
        ordering = request.GET.get('ordering', 'last_name')
        doctors = doctors.order_by(ordering)
        
        serializer = DoctorPublicSerializer(doctors, many=True)
        
        return success_response(
            data={
                'doctors': serializer.data,
                'count': doctors.count()
            },
            message="Public doctor list retrieved successfully",
            status_code=status.HTTP_200_OK
        )
    
    except Exception as e:
        return error_response(
            message="An error occurred while retrieving public doctor list",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
