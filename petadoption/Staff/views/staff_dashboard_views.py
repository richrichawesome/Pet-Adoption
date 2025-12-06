from django.shortcuts import render, redirect
from Admin.models import User, Pet, Adoption_Applicaiton
from django.db.models import Count, Max
from django.utils.timezone import now, timedelta  # CHANGED THIS LINE

def staff_dashboard(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    # Get statistics for the dashboard
    total_pets = Pet.objects.count()
    available_pets = Pet.objects.filter(pet_status='available').count()
    adopted_pets = Pet.objects.filter(pet_status='adopted').count()
    pending_applications = Adoption_Applicaiton.objects.filter(adopt_status='pending').count()
    
    # Recent activity (last 7 days)
    week_ago = now() - timedelta(days=7)  # CHANGED THIS LINE - use now() instead of datetime.now()
    recent_pets = Pet.objects.filter(registered_at__gte=week_ago).count()
    recent_applications = Adoption_Applicaiton.objects.filter(submitted_at__gte=week_ago).count()
    
    # Get pets by species for chart
    pets_by_species = Pet.objects.values('pet_species').annotate(
        count=Count('pet_id')
    ).order_by('-count')
    
    # Calculate maximum count for bar scaling
    max_count = pets_by_species.aggregate(
        max_count=Max('count')
    )['max_count'] or 1  # Default to 1 if no pets
    
    # Get latest pending applications for quick review
    latest_applications = Adoption_Applicaiton.objects.filter(
        adopt_status='pending'
    ).select_related('pet', 'user').order_by('-submitted_at')[:5]
    
    # Get recently available pets
    recent_available_pets = Pet.objects.filter(
        pet_status='available'
    ).order_by('-registered_at')[:4]
    
    context = {
        "user": user,
        "active_page": "staff_dashboard",
        "total_pets": total_pets,
        "available_pets": available_pets,
        "adopted_pets": adopted_pets,
        "pending_applications": pending_applications,
        "recent_pets": recent_pets,
        "recent_applications": recent_applications,
        "pets_by_species": list(pets_by_species),
        "max_count": max_count,  # ADDED THIS
        "latest_applications": latest_applications,
        "recent_available_pets": recent_available_pets,
    }
    
    return render(request, 'main/staff_dashboard.html', context)