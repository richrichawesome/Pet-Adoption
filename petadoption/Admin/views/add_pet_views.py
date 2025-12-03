from django.shortcuts import render, redirect
from django.contrib import messages
from Admin.models import Pet, User, Trait

def add_pet(request):
    user_id = request.session.get('user_id')

    if not user_id:
        return redirect('login')

    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        messages.error(request, "User not found. Please login again.")
        return redirect('login')

    if request.method == 'POST':
        pet_name = request.POST.get('pet-name')
        pet_age = request.POST.get('pet-age')
        pet_species = request.POST.get('pet-species')
        pet_breed = request.POST.get('pet-breed')
        pet_med_history = request.FILES.get('pet_med_history')
        pet_image = request.FILES.get('pet_image')
        
        # Get traits as list of trait IDs
        pet_traits_ids = request.POST.getlist('pet_traits')

        # Validate required fields
        if not all([pet_name, pet_age, pet_species, pet_breed, pet_image]):
            messages.error(request, "Please fill in all required fields.")
            return redirect('add_pet')

        try:
            # Convert age to integer
            pet_age = int(pet_age)
            
            # Create pet
            pet = Pet.objects.create(
                pet_name=pet_name,
                pet_age=pet_age,
                pet_species=pet_species,
                pet_breed=pet_breed,
                pet_med_history=pet_med_history,
                pet_image=pet_image,
                user=user
            )

            # Add traits if selected
            if pet_traits_ids:
                # Get Trait objects from IDs
                traits_to_add = Trait.objects.filter(trait_id__in=pet_traits_ids)
                pet.traits.set(traits_to_add)
                pet.save()

            messages.success(request, f"Pet '{pet_name}' registered successfully!")
            return redirect('add_pet')  # Or redirect to pet list: return redirect('pet_list')

        except ValueError:
            messages.error(request, "Please enter a valid age.")
            return redirect('add_pet')
        except Exception as e:
            messages.error(request, f"Error registering pet: {str(e)}")
            return redirect('add_pet')

    # GET request - show form
    traits = Trait.objects.all().order_by('trait_name')

    return render(request, 'main/add_pet.html', {
        "user": user,
        "active_page": "add_pet",
        "traits": traits,
    })