from jose import jwt, JWTError
import os
import logging

logger = logging.getLogger(__name__)

SUPABASE_JWT_SECRET = os.getenv('SUPABASE_JWT_SECRET', '')

def verify_token(request):
    """
    Verify JWT token from Authorization header.
    Returns the user_id (sub) if valid, None otherwise.
    """
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    if not auth_header.startswith('Bearer '):
        return None
    token = auth_header.split('Bearer ')[1]
    try:
        if SUPABASE_JWT_SECRET:
            payload = jwt.decode(token, SUPABASE_JWT_SECRET, algorithms=['HS256'])
            return payload.get('sub')  # user_id from Supabase JWT
        else:
            # Fallback for development: accept any UUID-like token
            import re
            if re.match(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', token, re.I):
                return token
            return None
    except JWTError as e:
        logger.warning(f"JWT verification failed: {e}")
        return None
