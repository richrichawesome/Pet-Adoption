from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from Admin.models import User, Pet, Trait, Adoption_Applicaiton
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import FileSystemStorage
import json
import os
from Admin.utils import log_audit

def adoption_page(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    # Check if user has any pending applications
    pending_applications = Adoption_Applicaiton.objects.filter(
        user=user, 
        adopt_status='pending'
    ).count()
    
    # Get all traits for the filter
    all_traits = Trait.objects.all().order_by('trait_name')
    
    # Get filter parameters
    selected_traits = request.GET.getlist('traits')
    
    # Start with available pets
    available_pets = Pet.objects.filter(pet_status='available').order_by('-registered_at')
    
    # Calculate match percentage for each pet if traits are selected
    if selected_traits:
        # Convert trait IDs to integers
        trait_ids = [int(tid) for tid in selected_traits if tid.isdigit()]
        
        # Get pets that have at least one matching trait
        filtered_pets = []
        for pet in available_pets:
            pet_trait_ids = pet.traits.values_list('trait_id', flat=True)
            
            # Count how many selected traits this pet has
            matching_traits = len(set(trait_ids) & set(pet_trait_ids))
            if matching_traits > 0:
                # Calculate percentage match
                match_percentage = int((matching_traits / len(trait_ids)) * 100)
                
                # Create match details for display
                match_details = {
                    'match_count': matching_traits,
                    'total_selected': len(trait_ids),
                    'percentage': match_percentage,
                    'match_level': get_match_level(match_percentage)
                }
                
                filtered_pets.append({
                    'pet': pet,
                    'match_score': matching_traits,
                    'match_percentage': match_percentage,
                    'match_details': match_details
                })
        
        # Sort by match percentage (descending), then match count, then registration date
        filtered_pets.sort(key=lambda x: (-x['match_percentage'], -x['match_score'], x['pet'].registered_at))
        
        # Extract just the pet objects for pagination
        pets_list = [item['pet'] for item in filtered_pets]
        
        # Create paginator with the filtered list
        paginator = Paginator(pets_list, 12)
        page_number = request.GET.get('page')
        pets = paginator.get_page(page_number)
        
        # Add match information back to paginated pets
        for pet in pets:
            for item in filtered_pets:
                if item['pet'].pet_id == pet.pet_id:
                    pet.match_score = item['match_score']
                    pet.match_percentage = item['match_percentage']
                    pet.match_details = item['match_details']
                    break
    else:
        # No filtering, just paginate normally
        paginator = Paginator(available_pets, 12)
        page_number = request.GET.get('page')
        pets = paginator.get_page(page_number)
    
    context = {
        "user": user,
        "active_page": "adoption_page",
        "pets": pets,
        "all_traits": all_traits,
        "selected_traits": [int(tid) for tid in selected_traits if tid.isdigit()],
        "has_pending_applications": pending_applications > 0,
        "pending_applications_count": pending_applications,
    }
    
    return render(request, 'main/adoption_page.html', context)

def get_match_level(percentage):
    """Determine match level based on percentage"""
    if percentage >= 90:
        return "Perfect Match"
    elif percentage >= 75:
        return "Great Match"
    elif percentage >= 60:
        return "Good Match"
    elif percentage >= 40:
        return "Fair Match"
    elif percentage >= 20:
        return "Some Match"
    else:
        return "Low Match"

@csrf_exempt
def submit_adoption_application(request, pet_id):
    """Handle adoption application submission"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return JsonResponse({'success': False, 'message': 'Not logged in'}, status=401)
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request method'}, status=400)
    
    try:
        user = User.objects.get(pk=user_id)
        pet = Pet.objects.get(pet_id=pet_id)
        
        # Check if pet is available
        if pet.pet_status != 'available':
            return JsonResponse({'success': False, 'message': 'Pet is not available for adoption'})
        
        # Check if user already has a pending application for this pet
        existing_application = Adoption_Applicaiton.objects.filter(
            user=user,
            pet=pet,
            adopt_status='pending'
        ).first()
        
        if existing_application:
            return JsonResponse({
                'success': False, 
                'message': 'You already have a pending application for this pet'
            })
        
        # IMPORTANT: When using FormData in JavaScript, use request.POST (not json.loads)
        home_environment = request.POST.get('home_environment', '')
        experience_with_pets = request.POST.get('experience_with_pets', '')
        reason_for_adoption = request.POST.get('reason_for_adoption', '')
        
        # Handle file upload
        if 'id_upload' not in request.FILES:
            return JsonResponse({'success': False, 'message': 'ID upload is required'})
        
        id_upload = request.FILES['id_upload']
        
        # Validate required fields
        if not all([home_environment, experience_with_pets, reason_for_adoption]):
            return JsonResponse({'success': False, 'message': 'All fields are required'})
        
        # Create adoption application
        application = Adoption_Applicaiton.objects.create(
            user=user,
            pet=pet,
            home_environment=home_environment,
            experience_with_pets=experience_with_pets,
            reason_for_adoption=reason_for_adoption,
            id_upload=id_upload,
            adopt_status='pending'
        )
        log_audit(
            user,
            "Submit Adoption Application",
            f"Submitted adoption application #{application.adopt_id} for pet {pet.pet_name}",
            request
        )
        
        return JsonResponse({
            'success': True, 
            'message': 'Adoption application submitted successfully!',
            'application_id': application.adopt_id
        })
        
    except User.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'User not found'}, status=404)
    except Pet.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Pet not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


def adopt_pet(request, pet_id):
    """Legacy endpoint - redirect to application submission"""
    return JsonResponse({
        'success': False, 
        'message': 'Please use the adoption application form',
        'redirect': True
    })