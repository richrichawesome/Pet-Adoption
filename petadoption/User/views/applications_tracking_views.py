from django.shortcuts import render, redirect
from django.http import JsonResponse
from Admin.models import User, Adoption_Applicaiton
from django.views.decorators.csrf import csrf_exempt
import json
from Admin.utils import log_audit

def my_applications(request):
    """View for users to track their adoption applications"""
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    # Get all applications for this user
    all_applications = Adoption_Applicaiton.objects.filter(
        user=user
    ).select_related('pet').order_by('-submitted_at')
    
    # Count by status
    pending_count = all_applications.filter(adopt_status='pending').count()
    approved_count = all_applications.filter(adopt_status='approved').count()
    rejected_count = all_applications.filter(adopt_status='rejected').count()
    
    context = {
        "active_page": "my_applications",
        "user": user,
        "applications": all_applications,
        "pending_count": pending_count,
        "approved_count": approved_count,
        "rejected_count": rejected_count,
        "total_count": all_applications.count(),
    }
    
    return render(request, 'main/applications_tracking.html', context)

@csrf_exempt
def withdraw_application(request, application_id):
    """Allow users to withdraw pending applications"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return JsonResponse({'success': False, 'message': 'Not logged in'}, status=401)
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request method'}, status=400)
    
    try:
        user = User.objects.get(pk=user_id)
        application = Adoption_Applicaiton.objects.get(
            adopt_id=application_id,
            user=user
        )
        
        # Check if application can be withdrawn (only pending)
        if application.adopt_status != 'pending':
            return JsonResponse({
                'success': False, 
                'message': 'Only pending applications can be withdrawn'
            })
        
        # Update status to withdrawn
        application.adopt_status = 'withdrawn'
        application.save()
        log_audit(
            user,
            "Withdraw Application",
            f"Withdrew adoption application #{application.adopt_id} for pet {application.pet.pet_name}",
            request
        )
        
        return JsonResponse({
            'success': True, 
            'message': 'Application withdrawn successfully'
        })
        
    except Adoption_Applicaiton.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Application not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)