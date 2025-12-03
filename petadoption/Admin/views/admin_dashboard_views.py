from django.shortcuts import render, redirect
from ..models import User
from ..models import User, Pet, Role
from ..models import Adoption_Applicaiton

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
    
    # You can also get recent staff registrations
    recent_staff = User.objects.filter(role__role_id=2).order_by('-created_at')[:3]
    
    context = {
        "user": user,
        "active_page": "admin_dashboard",
        "available_pets_count": available_pets_count,
        "adopted_pets_count": adopted_pets_count,
        "staff_count": staff_count,
        "pending_applications_count": pending_applications_count,
        "recent_pets": recent_pets,
        "recent_staff": recent_staff,
    }
    
    return render(request, 'main/admin_dashboard.html', context)