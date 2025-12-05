from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.contrib.auth.hashers import make_password
from Admin.models import User, Role, Pet
from datetime import datetime

def manage_staff(request):
    user_id = request.session.get('user_id')
    
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    # Get all users
    all_users = User.objects.filter(role__role_id=2).order_by('-created_at')
    
    # Add pagination
    paginator = Paginator(all_users, 10)  # 10 items per page
    page_number = request.GET.get('page')
    users_page = paginator.get_page(page_number)
    
    # Get all roles for the edit form
    roles = Role.objects.all()
    
    context = {
        "user": user,
        "active_page": "manage_staff",
        "staff_members": users_page,
        "roles": roles,
    }
    
    return render(request, 'main/manage_staff.html', context)

# AJAX view to get staff data
def get_staff_data(request, user_id):
    """Get staff data for editing"""
    try:
        staff = User.objects.get(user_id=user_id)
        
        staff_data = {
            'user_id': staff.user_id,
            'username': staff.username,
            'user_fname': staff.user_fname,
            'user_lname': staff.user_lname,
            'user_email': staff.user_email,
            'role_id': staff.role.role_id if staff.role else None,
            'is_active': staff.is_active,
        }
        
        return JsonResponse({'success': True, 'staff': staff_data})
        
    except User.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'User not found'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

# AJAX view to get staff details for view modal
def get_staff_details(request, user_id):
    """Get staff details for view modal"""
    try:
        staff = User.objects.get(user_id=user_id)
        
        # Format date
        created_date = staff.created_at
        if created_date:
            created_date_str = created_date.strftime("%B %d, %Y")
        else:
            created_date_str = "N/A"
        
        # Get pets registered count
        pets_registered = Pet.objects.filter(user=staff).count()
        
        staff_data = {
            'user_id': staff.user_id,
            'username': staff.username,
            'user_fname': staff.user_fname,
            'user_lname': staff.user_lname,
            'user_email': staff.user_email,
            'role_name': staff.role.role_name if staff.role else "N/A",
            'is_active': staff.is_active,
            'created_at': created_date_str,
            'pets_registered': pets_registered,
        }
        
        return JsonResponse({'success': True, 'staff': staff_data})
        
    except User.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'User not found'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

# AJAX view to update staff
def update_staff(request, user_id):
    """Update staff member details"""
    user_id_session = request.session.get('user_id')
    
    if not user_id_session:
        return JsonResponse({'success': False, 'message': 'Not logged in'})
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request method'})
    
    try:
        # Get current user (admin performing the update)
        current_user = User.objects.get(pk=user_id_session)
        
        # Get staff member to update
        staff = User.objects.get(user_id=user_id)
        
        # Update fields
        staff.user_fname = request.POST.get('first_name')
        staff.user_lname = request.POST.get('last_name')
        staff.user_email = request.POST.get('email')
        staff.username = request.POST.get('username')
        
        # Update role if provided
        role_id = request.POST.get('role')
        if role_id:
            try:
                role = Role.objects.get(role_id=role_id)
                staff.role = role
            except Role.DoesNotExist:
                return JsonResponse({'success': False, 'message': 'Role not found'})
        
        # Update status
        status = request.POST.get('status', 'true')
        staff.is_active = (status.lower() == 'true')
        
        # Update password if provided
        password = request.POST.get('password')
        if password:
            if len(password) >= 8:
                staff.user_pass = make_password(password)
            else:
                return JsonResponse({'success': False, 'message': 'Password must be at least 8 characters'})
        
        staff.save()
        
        return JsonResponse({'success': True, 'message': 'Staff updated successfully'})
        
    except User.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Staff member not found'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

# In Admin/views/manage_staff_views.py, add this function:
def delete_staff(request, user_id):
    """Delete staff member"""
    user_id_session = request.session.get('user_id')
    
    if not user_id_session:
        return JsonResponse({'success': False, 'message': 'Not logged in'})
    
    try:
        current_user = User.objects.get(pk=user_id_session)
        
        # Check if trying to delete yourself
        if int(user_id) == current_user.user_id:
            return JsonResponse({'success': False, 'message': 'Cannot delete your own account'})
        
        staff = User.objects.get(user_id=user_id)
        
        # Get staff info before deletion
        staff_info = f"{staff.username} ({staff.user_fname} {staff.user_lname})"
        
        # Soft delete (set inactive)
        staff.is_active = False
        staff.save()
        
        # Log the deletion
        from ..utils import log_audit
        log_audit(
            current_user,
            "Delete Staff",
            f"Deactivated staff member: {staff_info}",
            request
        )
        
        return JsonResponse({'success': True, 'message': 'Staff member deactivated successfully'})
        
    except User.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Staff member not found'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})