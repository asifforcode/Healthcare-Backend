"""
Authentication views for user registration, login, and profile management.
"""
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import login
from django.shortcuts import get_object_or_404
from healthcare_project.utils import success_response, error_response
from healthcare_project.decorators import jwt_required, public_endpoint
from .models import User
from .serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer, 
    UserProfileSerializer,
    ChangePasswordSerializer
)


@api_view(['POST'])
@public_endpoint
def register_user(request):
    """
    Register a new user account.
    """
    try:
        serializer = UserRegistrationSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.save()
            
            # Generate JWT tokens for the new user
            refresh = RefreshToken.for_user(user)
            access_token = refresh.access_token
            
            response_data = {
                'user': UserProfileSerializer(user).data,
                'tokens': {
                    'access': str(access_token),
                    'refresh': str(refresh),
                }
            }
            
            return success_response(
                data=response_data,
                message="User registered successfully",
                status_code=status.HTTP_201_CREATED
            )
        
        return error_response(
            message="Registration failed. Please check your input data.",
            details=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    except Exception as e:
        return error_response(
            message="An error occurred during registration",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@public_endpoint
def login_user(request):
    """
    Authenticate user and return JWT tokens.
    """
    try:
        serializer = UserLoginSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            access_token = refresh.access_token
            
            # Update last login
            login(request, user)
            
            response_data = {
                'user': UserProfileSerializer(user).data,
                'tokens': {
                    'access': str(access_token),
                    'refresh': str(refresh),
                }
            }
            
            return success_response(
                data=response_data,
                message="Login successful",
                status_code=status.HTTP_200_OK
            )
        
        return error_response(
            message="Login failed. Please check your credentials.",
            details=serializer.errors,
            status_code=status.HTTP_401_UNAUTHORIZED
        )
    
    except Exception as e:
        return error_response(
            message="An error occurred during login",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@authentication_classes([])  # No authentication required
@permission_classes([permissions.AllowAny])
def logout_user(request):
    """
    Logout user by blacklisting the refresh token.
    """
    try:
        refresh_token = request.data.get('refresh_token')
        
        if not refresh_token:
            return error_response(
                message="Refresh token is required for logout",
                status_code=status.HTTP_400_BAD_REQUEST
            )
        
        token = RefreshToken(refresh_token)
        token.blacklist()
        
        return success_response(
            message="Successfully logged out",
            status_code=status.HTTP_200_OK
        )
    
    except Exception as e:
        return error_response(
            message="An error occurred during logout",
            details={'error': str(e)},
            status_code=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
@jwt_required
def get_user_profile(request):
    """
    Get current user's profile information.
    """
    try:
        serializer = UserProfileSerializer(request.user)
        
        return success_response(
            data=serializer.data,
            message="Profile retrieved successfully",
            status_code=status.HTTP_200_OK
        )
    
    except Exception as e:
        return error_response(
            message="An error occurred while retrieving profile",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['PUT', 'PATCH'])
@jwt_required
def update_user_profile(request):
    """
    Update current user's profile information.
    """
    try:
        partial = request.method == 'PATCH'
        serializer = UserProfileSerializer(
            request.user,
            data=request.data,
            partial=partial
        )
        
        if serializer.is_valid():
            user = serializer.save()
            
            return success_response(
                data=UserProfileSerializer(user).data,
                message="Profile updated successfully",
                status_code=status.HTTP_200_OK
            )
        
        return error_response(
            message="Profile update failed. Please check your input data.",
            details=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    except Exception as e:
        return error_response(
            message="An error occurred while updating profile",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@jwt_required
def change_password(request):
    """
    Change user's password.
    """
    try:
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            serializer.save()
            
            return success_response(
                message="Password changed successfully",
                status_code=status.HTTP_200_OK
            )
        
        return error_response(
            message="Password change failed. Please check your input.",
            details=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    except Exception as e:
        return error_response(
            message="An error occurred while changing password",
            details={'error': str(e)},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
