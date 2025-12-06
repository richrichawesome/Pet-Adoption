from django.shortcuts import render, redirect
from django.contrib import messages
from Admin.models import Pet, User, Trait
from Admin.utils import log_audit

def add_pet(request):
    user_id = request.session.get('user_id')

    if not user_id:
        messages.error(request, "You need to log in first.", extra_tags='modal-error')
        return redirect('login')

    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        messages.error(request, "User not found. Please login again.", extra_tags='modal-error')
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
            messages.error(request, "Please fill in all required fields marked with *", extra_tags='modal-error')
            return render(request, 'main/add_pet.html', {
                "user": user,
                "active_page": "add_pet",
                "traits": Trait.objects.all().order_by('trait_name'),
                "show_modal": True,
                "modal_type": "error"
            })

        # Validate file types
        if pet_med_history:
            file_extension = pet_med_history.name.lower().split('.')[-1]
            if file_extension not in ['jpg', 'jpeg', 'png', 'pdf']:
                messages.error(request, f"Medical history file must be JPG, PNG, or PDF. You uploaded: .{file_extension}", extra_tags='modal-error')
                return render(request, 'main/add_pet.html', {
                    "user": user,
                    "active_page": "add_pet",
                    "traits": Trait.objects.all().order_by('trait_name'),
                    "show_modal": True,
                    "modal_type": "error"
                })
        
        if pet_image:
            allowed_image_extensions = ['jpg', 'jpeg', 'png', 'gif', 'webp']
            image_extension = pet_image.name.lower().split('.')[-1]
            if image_extension not in allowed_image_extensions:
                messages.error(request, f"Image must be JPG, PNG, GIF, or WebP. You uploaded: .{image_extension}", extra_tags='modal-error')
                return render(request, 'main/add_pet.html', {
                    "user": user,
                    "active_page": "add_pet",
                    "traits": Trait.objects.all().order_by('trait_name'),
                    "show_modal": True,
                    "modal_type": "error"
                })
            if pet_image.size > 5 * 1024 * 1024:  # 5MB limit
                messages.error(request, "Image file is too large. Maximum size is 5MB.", extra_tags='modal-error')
                return render(request, 'main/add_pet.html', {
                    "user": user,
                    "active_page": "add_pet",
                    "traits": Trait.objects.all().order_by('trait_name'),
                    "show_modal": True,
                    "modal_type": "error"
                })

        try:
            # Convert age to integer
            pet_age = int(pet_age)
            
            # Additional age validation
            if pet_age < 0 or pet_age > 30:
                messages.error(request, "Pet age must be between 0 and 30 years.", extra_tags='modal-error')
                return render(request, 'main/add_pet.html', {
                    "user": user,
                    "active_page": "add_pet",
                    "traits": Trait.objects.all().order_by('trait_name'),
                    "show_modal": True,
                    "modal_type": "error"
                })
            
            # Check if pet with same name already exists for this user
            existing_pet = Pet.objects.filter(pet_name__iexact=pet_name, user=user).first()
            if existing_pet:
                messages.warning(request, f"You already have a pet named '{pet_name}'. Please use a different name.", extra_tags='modal-warning')
                return render(request, 'main/add_pet.html', {
                    "user": user,
                    "active_page": "add_pet",
                    "traits": Trait.objects.all().order_by('trait_name'),
                    "show_modal": True,
                    "modal_type": "warning"
                })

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
                # Limit to 10 traits
                if len(pet_traits_ids) > 10:
                    pet_traits_ids = pet_traits_ids[:10]
                
                # Get Trait objects from IDs
                traits_to_add = Trait.objects.filter(trait_id__in=pet_traits_ids)
                pet.traits.set(traits_to_add)
                pet.save()

            # Success message with pet details
            success_message = f"""
            <div class='modal-success-header'>
                <div class='modal-icon'>🎉</div>
                <h3>Pet Registered Successfully!</h3>
            </div>
            <div class='modal-pet-details'>
                <div class='detail-row'>
                    <span class='detail-label'>Name:</span>
                    <span class='detail-value'>{pet_name}</span>
                </div>
                <div class='detail-row'>
                    <span class='detail-label'>Age:</span>
                    <span class='detail-value'>{pet_age} years</span>
                </div>
                <div class='detail-row'>
                    <span class='detail-label'>Species:</span>
                    <span class='detail-value'>{pet_species}</span>
                </div>
                <div class='detail-row'>
                    <span class='detail-label'>Breed:</span>
                    <span class='detail-value'>{pet_breed}</span>
                </div>
                <div class='detail-row'>
                    <span class='detail-label'>Traits:</span>
                    <span class='detail-value'>{pet.traits.count()} selected</span>
                </div>
            </div>
            <p class='modal-success-note'>Your pet has been successfully registered to the system.</p>
            """
            
            messages.success(request, success_message, extra_tags='modal-success')
            log_audit(
                user,
                "Add Pet", 
                f"Added new pet: {pet.pet_name} (ID: {pet.pet_id})", 
                request
            )
            
            # Return with modal trigger
            return render(request, 'main/add_pet.html', {
                "user": user,
                "active_page": "add_pet",
                "traits": Trait.objects.all().order_by('trait_name'),
                "show_modal": True,
                "modal_type": "success",
                "clear_form": True  # Flag to clear form after success
            })

        except ValueError:
            messages.error(request, "Please enter a valid age (numbers only).", extra_tags='modal-error')
            return render(request, 'main/add_pet.html', {
                "user": user,
                "active_page": "add_pet",
                "traits": Trait.objects.all().order_by('trait_name'),
                "show_modal": True,
                "modal_type": "error"
            })
        except Exception as e:
            messages.error(request, f"Error registering pet: {str(e)}", extra_tags='modal-error')
            return render(request, 'main/add_pet.html', {
                "user": user,
                "active_page": "add_pet",
                "traits": Trait.objects.all().order_by('trait_name'),
                "show_modal": True,
                "modal_type": "error"
            })

    # GET request - show form
    traits = Trait.objects.all().order_by('trait_name')

    

    return render(request, 'main/add_pet.html', {
        "user": user,
        "active_page": "add_pet",
        "traits": traits,
        "show_modal": False
    })