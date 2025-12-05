# Admin/views/admin_dashboard_views.py
from django.shortcuts import render, redirect
from ..models import User, Pet, Role, Adoption_Applicaiton, AuditLog
from django.db.models import Count
from django.db.models.functions import TruncMonth
from datetime import datetime, timedelta

def admin_dashboard(request):
    user_id = request.session.get('user_id')
    
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    # fetch available pets
    available_pets_count = Pet.objects.filter(pet_status='available').count()
    
    # fetch adopted pets
    adopted_pets_count = Pet.objects.filter(pet_status='adopted').count()
    
    # fetch staff #
    staff_count = User.objects.filter(role__role_id=2, is_active=True).count()
    
    pending_applications_count = Adoption_Applicaiton.objects.filter(adopt_status='pending').count()
    
    # Get recent pets (last 5 registered pets)
    recent_pets = Pet.objects.all().order_by('-registered_at')[:5]
    
    # Monthly adoption statistics - FIXED: Use submitted_at instead of updated_at
    last_6_months = datetime.now() - timedelta(days=180)
    monthly_approved = Adoption_Applicaiton.objects.filter(
        adopt_status='approved',
        submitted_at__gte=last_6_months  # CHANGED: updated_at -> submitted_at
    ).count()
    
    # Adoption trends (last 6 months) - FIXED: Use submitted_at instead of updated_at
    adoption_trends = Adoption_Applicaiton.objects.filter(
        adopt_status='approved',
        submitted_at__gte=last_6_months  # CHANGED: updated_at -> submitted_at
    ).annotate(
        month=TruncMonth('submitted_at')  # CHANGED: updated_at -> submitted_at
    ).values('month').annotate(
        count=Count('adopt_id')
    ).order_by('-month')[:6]
    
    # Format month names
    for trend in adoption_trends:
        trend['month'] = trend['month'].strftime("%B %Y")
    
    # Species distribution
    species_distribution = Pet.objects.values('pet_species').annotate(
        count=Count('pet_id')
    ).order_by('-count')[:10]
    
    # Recent audit logs
    try:
        recent_logs = AuditLog.objects.select_related('user').order_by('-created_at')[:10]
    except:
        recent_logs = []
    
    context = {
        "user": user,
        "active_page": "admin_dashboard",
        "available_pets_count": available_pets_count,
        "adopted_pets_count": adopted_pets_count,
        "staff_count": staff_count,
        "pending_applications_count": pending_applications_count,
        "recent_pets": recent_pets,
        "monthly_approved": monthly_approved,
        "adoption_trends": list(adoption_trends),
        "species_distribution": list(species_distribution),
        "recent_logs": recent_logs,
        "total_pets_count": available_pets_count + adopted_pets_count,
    }
    
    return render(request, 'main/admin_dashboard.html', context)