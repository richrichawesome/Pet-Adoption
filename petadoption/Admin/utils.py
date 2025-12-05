# Admin/utils.py
from django.utils.timezone import now
from .models import AuditLog

def log_audit(user, action, description, request=None):
    """Helper function to create audit logs"""
    audit_log = AuditLog(
        user=user,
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