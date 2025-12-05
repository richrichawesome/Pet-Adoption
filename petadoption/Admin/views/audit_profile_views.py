# Admin/views/audit_profile_views.py
from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.hashers import make_password
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.db.models.functions import TruncMonth
from datetime import datetime, timedelta
import csv
from ..models import User, Pet, Adoption_Applicaiton, AuditLog
from ..utils import log_audit

def view_logs(request):
    """View audit logs"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    # Only admin can view logs
    if user.role.role_id != 3:
        return redirect('admin_dashboard')
    
    # Get filter parameters
    action_filter = request.GET.get('action', '')
    user_filter = request.GET.get('user', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    # Start with all logs
    logs = AuditLog.objects.select_related('user').all()
    
    # Apply filters
    if action_filter:
        logs = logs.filter(action__icontains=action_filter)
    
    if user_filter:
        logs = logs.filter(
            Q(user__username__icontains=user_filter) | 
            Q(user__user_fname__icontains=user_filter) |
            Q(user__user_lname__icontains=user_filter)
        )
    
    if date_from:
        try:
            date_from_obj = datetime.strptime(date_from, '%Y-%m-%d')
            logs = logs.filter(created_at__date__gte=date_from_obj)
        except ValueError:
            pass
    
    if date_to:
        try:
            date_to_obj = datetime.strptime(date_to, '%Y-%m-%d')
            logs = logs.filter(created_at__date__lte=date_to_obj)
        except ValueError:
            pass
    
    # Pagination
    paginator = Paginator(logs, 50)
    page_number = request.GET.get('page')
    logs_page = paginator.get_page(page_number)
    
    # Log this action
    log_audit(user, "View Logs", "Viewed audit trail logs", request)
    
    context = {
        "user": user,
        "active_page": "view_logs",
        "logs": logs_page,
        "action_filter": action_filter,
        "user_filter": user_filter,
        "date_from": date_from,
        "date_to": date_to,
    }
    
    return render(request, 'main/view_logs.html', context)

def export_logs(request):
    """Export logs to CSV"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    # Only admin can export logs
    if user.role.role_id != 3:
        return redirect('admin_dashboard')
    
    # Get filter parameters
    action_filter = request.GET.get('action', '')
    user_filter = request.GET.get('user', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    # Get filtered logs
    logs = AuditLog.objects.select_related('user').all()
    
    if action_filter:
        logs = logs.filter(action__icontains=action_filter)
    
    if user_filter:
        logs = logs.filter(
            Q(user__username__icontains=user_filter) | 
            Q(user__user_fname__icontains=user_filter) |
            Q(user__user_lname__icontains=user_filter)
        )
    
    if date_from:
        try:
            date_from_obj = datetime.strptime(date_from, '%Y-%m-%d')
            logs = logs.filter(created_at__date__gte=date_from_obj)
        except ValueError:
            pass
    
    if date_to:
        try:
            date_to_obj = datetime.strptime(date_to, '%Y-%m-%d')
            logs = logs.filter(created_at__date__lte=date_to_obj)
        except ValueError:
            pass
    
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="audit_logs_export.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Timestamp', 'User', 'Action', 'Description', 'IP Address'])
    
    for log in logs:
        writer.writerow([
            log.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            log.user.username if log.user else "System",
            log.action,
            log.description[:200],
            log.ip_address or "N/A"
        ])
    
    # Log this action
    log_audit(user, "Export Logs", f"Exported {logs.count()} audit logs to CSV", request)
    
    return response

def manage_profile(request):
    """Manage admin profile"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    context = {
        "user": user,
        "active_page": "manage_profile",
    }
    
    return render(request, 'main/manage_profile.html', context)

def update_profile(request):
    """Update admin profile"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return JsonResponse({'success': False, 'message': 'Not logged in'})
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request method'})
    
    try:
        user = User.objects.get(pk=user_id)
        
        # Get form data
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        username = request.POST.get('username')
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        # Verify current password
        if not user.check_password(current_password):
            return JsonResponse({'success': False, 'message': 'Current password is incorrect'})
        
        # Check if username is already taken by another user
        if username != user.username:
            if User.objects.filter(username=username).exclude(pk=user_id).exists():
                return JsonResponse({'success': False, 'message': 'Username already taken'})
        
        # Check if email is already taken by another user
        if email != user.user_email:
            if User.objects.filter(user_email=email).exclude(pk=user_id).exists():
                return JsonResponse({'success': False, 'message': 'Email already registered'})
        
        # Update password if provided
        if new_password:
            if new_password != confirm_password:
                return JsonResponse({'success': False, 'message': 'New passwords do not match'})
            
            if len(new_password) < 8:
                return JsonResponse({'success': False, 'message': 'Password must be at least 8 characters'})
            
            user.user_pass = make_password(new_password)
        
        # Update other fields
        user.user_fname = first_name
        user.user_lname = last_name
        user.user_email = email
        user.username = username
        user.save()
        
        # Log this action
        log_audit(user, "Update Profile", "Updated personal profile information", request)
        
        return JsonResponse({'success': True, 'message': 'Profile updated successfully'})
        
    except User.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'User not found'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

def export_reports(request):
    """Export various reports"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    # Only admin can export reports
    if user.role.role_id != 3:
        return redirect('admin_dashboard')
    
    context = {
        "user": user,
        "active_page": "export_reports",
    }
    
    return render(request, 'main/export_reports.html', context)

def export_adoption_report(request):
    """Export adoption report to CSV"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    # Only admin can export reports
    if user.role.role_id != 3:
        return redirect('admin_dashboard')
    
    # Get date range from request
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    # Get adoption applications
    applications = Adoption_Applicaiton.objects.select_related('user', 'pet').all()
    
    if date_from:
        try:
            date_from_obj = datetime.strptime(date_from, '%Y-%m-%d')
            applications = applications.filter(submitted_at__date__gte=date_from_obj)  # FIXED
        except ValueError:
            pass
    
    if date_to:
        try:
            date_to_obj = datetime.strptime(date_to, '%Y-%m-%d')
            applications = applications.filter(submitted_at__date__lte=date_to_obj)  # FIXED
        except ValueError:
            pass
    
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="adoption_report.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Application ID', 'Applicant', 'Pet', 'Species', 'Status', 
                     'Submitted Date', 'Review Result'])
    
    for app in applications:
        # Check if there's a review (Adoption_Review model)
        review_result = "Not Reviewed"
        try:
            review = app.adoption_review  # Check if this relation exists
            review_result = review.review_result if review else "Not Reviewed"
        except:
            # If the relation doesn't exist or there's no review
            review_result = "Not Reviewed"
        
        writer.writerow([
            app.adopt_id,
            f"{app.user.user_fname} {app.user.user_lname}",
            app.pet.pet_name,
            app.pet.pet_species,
            app.adopt_status,
            app.submitted_at.strftime("%Y-%m-%d"),  # FIXED
            review_result
        ])
    
    # Log this action
    log_audit(user, "Export Report", f"Exported adoption report with {applications.count()} records", request)
    
    return response