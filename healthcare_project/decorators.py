"""
Custom decorators for authentication and permissions
"""
from functools import wraps
from rest_framework.decorators import authentication_classes, permission_classes
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework import permissions


def jwt_required(func):
    """
    Decorator that adds JWT authentication and IsAuthenticated permission
    """
    @wraps(func)
    @authentication_classes([JWTAuthentication])
    @permission_classes([permissions.IsAuthenticated])
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper


def public_endpoint(func):
    """
    Decorator that explicitly allows any access without authentication
    """
    @wraps(func)
    @authentication_classes([])
    @permission_classes([permissions.AllowAny])
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper
