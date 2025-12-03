from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from Admin.models import Pet, User, Trait

def registered_pet(request):
    user_id = request.session.get('user_id')
    
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    # Get all pets from the database
    all_pets = Pet.objects.all().order_by('-registered_at')
    
    # Add pagination
    from django.core.paginator import Paginator
    paginator = Paginator(all_pets, 10)
    page_number = request.GET.get('page')
    pets = paginator.get_page(page_number)
    
    # Get all traits for the edit form
    traits = Trait.objects.all().order_by('trait_name')
    
    context = {
        "user": user,
        "active_page": "registered_pet",
        "pets": pets,
        "total_pets": all_pets.count(),
        "traits": traits,
    }
    
    return render(request, 'main/registered_pet.html', context)


def edit_pet(request, pet_id):
    """Handle pet editing"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    # Get the pet object
    pet = get_object_or_404(Pet, pet_id=pet_id)
    
    if request.method == 'POST':
        pet_name = request.POST.get('pet-name')
        pet_age = request.POST.get('pet-age')
        pet_species = request.POST.get('pet-species')
        pet_breed = request.POST.get('pet-breed')
        pet_status = request.POST.get('pet-status')
        pet_med_history = request.FILES.get('pet_med_history')
        pet_image = request.FILES.get('pet_image')
        
        # Get traits as list of trait IDs
        pet_traits_ids = request.POST.getlist('pet_traits')

        # Validate required fields
        if not all([pet_name, pet_age, pet_species, pet_breed]):
            messages.error(request, "Please fill in all required fields.")
            return redirect('registered_pet')

        try:
            # Update pet fields
            pet.pet_name = pet_name
            pet.pet_age = int(pet_age)
            pet.pet_species = pet_species
            pet.pet_breed = pet_breed
            
            if pet_status:
                pet.pet_status = pet_status
            
            # Update files only if new ones are provided
            if pet_med_history:
                pet.pet_med_history = pet_med_history
            if pet_image:
                pet.pet_image = pet_image
            
            pet.save()

            # Update traits if selected
            if pet_traits_ids:
                traits_to_add = Trait.objects.filter(trait_id__in=pet_traits_ids)
                pet.traits.set(traits_to_add)
            else:
                pet.traits.clear()

            messages.success(request, f"Pet '{pet_name}' updated successfully!")
            return redirect('registered_pet')

        except ValueError:
            messages.error(request, "Please enter a valid age.")
            return redirect('registered_pet')
        except Exception as e:
            messages.error(request, f"Error updating pet: {str(e)}")
            return redirect('registered_pet')
    
    return redirect('registered_pet')


def get_pet_data(request, pet_id):
    """Return pet data as JSON for the edit modal"""
    try:
        pet = Pet.objects.get(pet_id=pet_id)
        pet_traits = list(pet.traits.values_list('trait_id', flat=True))
        
        data = {
            'pet_id': pet.pet_id,
            'pet_name': pet.pet_name,
            'pet_age': pet.pet_age,
            'pet_species': pet.pet_species,
            'pet_breed': pet.pet_breed,
            'pet_status': pet.pet_status,
            'pet_image_url': pet.pet_image.url if pet.pet_image else None,
            'pet_traits': pet_traits,
        }
        return JsonResponse(data)
    except Pet.DoesNotExist:
        return JsonResponse({'error': 'Pet not found'}, status=404)


def get_pet_details(request, pet_id):
    """Return complete pet details as JSON for the view modal"""
    try:
        pet = Pet.objects.get(pet_id=pet_id)
        pet_traits = list(pet.traits.values('trait_name'))
        
        data = {
            'pet_id': pet.pet_id,
            'pet_name': pet.pet_name,
            'pet_age': pet.pet_age,
            'pet_species': pet.pet_species,
            'pet_breed': pet.pet_breed,
            'pet_status': pet.pet_status,
            'pet_image_url': pet.pet_image.url if pet.pet_image else None,
            'pet_med_history_url': pet.pet_med_history.url if pet.pet_med_history else None,
            'pet_traits': pet_traits,
            'registered_by': f"{pet.user.user_fname} {pet.user.user_lname}",
            'registered_at': pet.registered_at.strftime('%B %d, %Y') if hasattr(pet, 'registered_at') else None,
        }
        return JsonResponse(data)
    except Pet.DoesNotExist:
        return JsonResponse({'error': 'Pet not found'}, status=404)