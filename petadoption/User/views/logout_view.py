from django.shortcuts import redirect
from django.views.decorators.http import require_POST
import logging

logger = logging.getLogger(__name__)

@require_POST
def logout_user(request):
    """
    Simple logout view that clears session and redirects to login page
    """
    try:
        # Clear all session data
        request.session.flush()
        
        # Alternative: Clear specific session keys
        if 'user_id' in request.session:
            del request.session['user_id']
        if 'username' in request.session:
            del request.session['username']
        if 'role_id' in request.session:
            del request.session['role_id']
            
        logger.info("User logged out successfully")
        
    except Exception as e:
        logger.error(f"Error during logout: {e}")
    
    # Always redirect to login page
    return redirect('login')