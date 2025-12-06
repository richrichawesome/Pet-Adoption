from django.shortcuts import redirect
from django.views.decorators.http import require_POST
from Admin.models import User
from Admin.utils import log_audit
import logging

logger = logging.getLogger(__name__)

@require_POST
def logout_user(request):
    """
    Logout view that logs the action and clears session
    """
    user_id = request.session.get('user_id')
    username = request.session.get('username')
    
    try:
        if user_id:
            try:
                user = User.objects.get(pk=user_id)
                # Log the logout
                log_audit(
                    user,
                    "Logout",
                    f"User logged out from IP: {request.META.get('REMOTE_ADDR', 'Unknown')}",
                    request
                )
            except User.DoesNotExist:
                log_audit(
                    None,
                    "Logout",
                    f"User {username} logged out (user not found in DB)",
                    request
                )
        
        # Clear all session data
        request.session.flush()
        
        logger.info(f"User {username} logged out successfully")
        
    except Exception as e:
        logger.error(f"Error during logout: {e}")
    
    # Always redirect to login page
    return redirect('login')