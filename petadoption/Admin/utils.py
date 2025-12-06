# Admin/utils.py
from django.utils.timezone import now
from django.contrib.auth.hashers import check_password
from .models import AuditLog, User

def log_audit(user, action, description, request=None):
    """Helper function to create audit logs"""
    audit_log = AuditLog(
        user=user,  # This can be None for system actions
        action=action,
        description=description
    )
    
    if request:
        # Get IP address
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            audit_log.ip_address = x_forwarded_for.split(',')[0]
        else:
            audit_log.ip_address = request.META.get('REMOTE_ADDR')
        
        # Get user agent
        audit_log.user_agent = request.META.get('HTTP_USER_AGENT', '')[:500]
    
    audit_log.save()
    return audit_log

def verify_current_password(user_id, current_password):
    """Helper to verify current password correctly"""
    try:
        user = User.objects.get(pk=user_id)
        # Use check_password function from Django's auth hashers
        return check_password(current_password, user.user_pass)
    except User.DoesNotExist:
        return False
