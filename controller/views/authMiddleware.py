"""
JWT Authentication Middleware for FunWattle API
Provides @token_required decorator for protecting views
"""
from functools import wraps
from rest_framework import status
from rest_framework.response import Response
from ..models import User


def token_required(view_func):
    """
    Decorator that verifies JWT token before allowing access.
    Sets request.user_id from the verified token payload.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        from ..middleware import verify_token

        user_id = verify_token(request)
        if user_id is None:
            return Response(
                {'error': 'Authentication required. Valid JWT token needed.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Verify user exists
        try:
            user = User.objects.get(id=user_id)
            request.auth_user = user
            request.user_id = user_id
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        return view_func(request, *args, **kwargs)
    return wrapper


def optional_token(view_func):
    """
    Decorator that optionally verifies JWT token if present.
    Sets request.user_id only if a valid token is provided.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        from ..middleware import verify_token

        user_id = verify_token(request)
        if user_id:
            try:
                user = User.objects.get(id=user_id)
                request.auth_user = user
                request.user_id = user_id
            except User.DoesNotExist:
                request.auth_user = None
                request.user_id = None
        else:
            request.auth_user = None
            request.user_id = None

        return view_func(request, *args, **kwargs)
    return wrapper
