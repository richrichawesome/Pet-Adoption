from django.shortcuts import render, redirect, get_object_or_404
from Admin.models import User, Adoption_Applicaiton, Pet, Adoption_Review
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
import json
from Admin.utils import log_audit

def pending_applications(request):
    user_id = request.session.get('user_id')
    
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    is_admin = False
    is_staff = False
    
    if user.username == 'admin':
        is_admin = True
    elif user.username == 'staff':
        is_staff = True
    
    if hasattr(user, 'role'):
        role_name_lower = user.role.role_name.lower() if user.role else ''
        if role_name_lower == 'admin':
            is_admin = True
        elif role_name_lower == 'staff':
            is_staff = True
    
    is_admin_or_staff = is_admin or is_staff
    
    if is_admin_or_staff:
        # admin and staff can see all pending applications
        applications = Adoption_Applicaiton.objects.filter(
            adopt_status='pending'
        ).order_by('-submitted_at')
        view_type = "Admin/Staff View - All Applications"
    else:
        # user can only see their own pending applications
        applications = Adoption_Applicaiton.objects.filter(
            user=user, 
            adopt_status='pending'
        ).order_by('-submitted_at')
        view_type = "User View - My Applications"
    
    print(f"{view_type}: Found {applications.count()} pending applications")
    
    paginator = Paginator(applications, 10)
    page_number = request.GET.get('page')
    applications_page = paginator.get_page(page_number)
    
    if is_admin_or_staff:
        pending_count = Adoption_Applicaiton.objects.filter(adopt_status='pending').count()
        approved_count = Adoption_Applicaiton.objects.filter(adopt_status='approved').count()
        rejected_count = Adoption_Applicaiton.objects.filter(adopt_status='rejected').count()
    else:
        pending_count = Adoption_Applicaiton.objects.filter(user=user, adopt_status='pending').count()
        approved_count = Adoption_Applicaiton.objects.filter(user=user, adopt_status='approved').count()
        rejected_count = Adoption_Applicaiton.objects.filter(user=user, adopt_status='rejected').count()
    
    context = {
        "user": user,
        "active_page": "pending_applications",
        "applications": applications_page,
        "pending_count": pending_count,
        "approved_count": approved_count,
        "rejected_count": rejected_count,
        "total_applications": pending_count + approved_count + rejected_count,
        "is_admin": is_admin,
        "is_staff": is_staff,
        "is_admin_or_staff": is_admin_or_staff,
    }
    
    return render(request, 'main/pending_applications.html', context)

def get_application_details(request, application_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return JsonResponse({'error': 'Not authenticated'}, status=401)
    
    try:
        user = User.objects.get(pk=user_id)
        application = Adoption_Applicaiton.objects.get(adopt_id=application_id)
        
        # Check if user is admin/staff or the application owner
        is_admin = (user.username == 'admin' or 
                   (hasattr(user, 'role') and user.role and 
                    user.role.role_name.lower() in ['admin', 'staff']))
        
        if not is_admin and application.user != user:
            return JsonResponse({'error': 'Access denied'}, status=403)
        
        data = {
            'application_id': application.adopt_id,
            'pet_name': application.pet.pet_name,
            'pet_species': application.pet.pet_species,
            'pet_breed': application.pet.pet_breed,
            'pet_age': application.pet.pet_age,
            'pet_status': application.pet.pet_status,
            'pet_image_url': application.pet.pet_image.url if application.pet.pet_image else '/static/default-pet.jpg',
            'home_environment': application.home_environment,
            'experience_with_pets': application.experience_with_pets,
            'reason_for_adoption': application.reason_for_adoption,
            'id_upload_url': application.id_upload.url if application.id_upload else '',
            'adopt_status': application.adopt_status,
            'submitted_at': application.submitted_at.strftime('%Y-%m-%d %H:%M:%S'),
            'user_id': application.user.user_id,
            'user_name': f"{application.user.user_fname} {application.user.user_lname}",
            'user_email': application.user.user_email,
        }
        return JsonResponse(data)
        
    except Adoption_Applicaiton.DoesNotExist:
        return JsonResponse({'error': 'Application not found or access denied'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
def cancel_application(request, application_id):
    """For regular users: Cancel their own application"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return JsonResponse({'success': False, 'message': 'Not logged in'}, status=401)
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request method'}, status=400)
    
    try:
        user = User.objects.get(pk=user_id)
        application = Adoption_Applicaiton.objects.get(
            adopt_id=application_id,
            user=user, 
            adopt_status='pending'  
        )
        
        application.delete()

        log_audit(
            user,
            "Cancel Application",
            f"Cancelled adoption application #{application.adopt_id} for pet {pet.pet_name}",
            request
        )
        
        return JsonResponse({
            'success': True, 
            'message': 'Application cancelled successfully'
        })
        
    except Adoption_Applicaiton.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Application not found or cannot be cancelled'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@csrf_exempt
def approve_application(request, application_id):
    """For admin/staff: Approve an adoption application"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return JsonResponse({'success': False, 'message': 'Not logged in'}, status=401)
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request method'}, status=400)
    
    try:
        user = User.objects.get(pk=user_id)
        
        # Check if user is admin or staff
        is_admin = (user.username == 'admin' or 
                   (hasattr(user, 'role') and user.role and 
                    user.role.role_name.lower() in ['admin', 'staff']))
        
        if not is_admin:
            return JsonResponse({'success': False, 'message': 'Access denied'}, status=403)
        
        application = Adoption_Applicaiton.objects.get(
            adopt_id=application_id,
            adopt_status='pending'
        )
        
        # Parse review content from request
        try:
            data = json.loads(request.body)
            review_content = data.get('review_content', 'Application approved.')
        except:
            review_content = 'Application approved.'
        
        # Update application status
        application.adopt_status = 'approved'
        application.save()
        
        # Update pet status to adopted
        pet = application.pet
        pet.pet_status = 'adopted'
        pet.save()
        
        # Create adoption review record
        try:
            Adoption_Review.objects.create(
                review_content=review_content,
                review_result='approved',
                adoption=application,
                pet=pet,
                reviewed_at=timezone.now()
            )
        except Exception as e:
            print(f"Error creating review record: {e}")
            # Continue even if review creation fails

        log_audit(
            user,
            "Approve Application",
            f"Approved adoption application #{application.adopt_id} for pet {pet.pet_name}",
            request
        )
        
        return JsonResponse({
            'success': True, 
            'message': 'Application approved successfully'
        })
        
    except Adoption_Applicaiton.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Application not found'}, status=404)
    except Exception as e:
        print(f"Error approving application: {e}")
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@csrf_exempt
def reject_application(request, application_id):
    """For admin/staff: Reject an adoption application"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return JsonResponse({'success': False, 'message': 'Not logged in'}, status=401)
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request method'}, status=400)
    
    try:
        user = User.objects.get(pk=user_id)
        
        # Check if user is admin or staff
        is_admin = (user.username == 'admin' or 
                   (hasattr(user, 'role') and user.role and 
                    user.role.role_name.lower() in ['admin', 'staff']))
        
        if not is_admin:
            return JsonResponse({'success': False, 'message': 'Access denied'}, status=403)
        
        application = Adoption_Applicaiton.objects.get(
            adopt_id=application_id,
            adopt_status='pending'
        )
        
        # Parse review content from request
        try:
            data = json.loads(request.body)
            review_content = data.get('review_content', 'Application rejected.')
        except:
            review_content = 'Application rejected.'
        
        # Update application status
        application.adopt_status = 'rejected'
        application.save()
        
        # Create adoption review record
        try:
            Adoption_Review.objects.create(
                review_content=review_content,
                review_result='rejected',
                adoption=application,
                pet=application.pet,
                reviewed_at=timezone.now()
            )
        except Exception as e:
            print(f"Error creating review record: {e}")
            # Continue even if review creation fails

                # Log this action
        log_audit(
            user,
            "Reject Application",
            f"Rejected adoption application #{application.adopt_id} for pet {application.pet.pet_name}",
            request
        )
        
        return JsonResponse({
            'success': True, 
            'message': 'Application rejected successfully'
        })
        
    except Adoption_Applicaiton.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Application not found'}, status=404)
    except Exception as e:
        print(f"Error rejecting application: {e}")
        return JsonResponse({'success': False, 'message': str(e)}, status=500)