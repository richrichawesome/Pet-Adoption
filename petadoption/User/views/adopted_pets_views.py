from django.shortcuts import render, redirect
from Admin.models import User, Adoption_Applicaiton, Pet

def adopted_pets(request):  
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')

    # Fetch approved adoption applications for this user
    adopted_applications = Adoption_Applicaiton.objects.filter(
        user=user,
        adopt_status='approved'
    ).select_related('pet')  # Use select_related to optimize database queries
    
    # You might want to also get pets with status 'adopted' directly
    # This gets pets that were adopted by this user through approved applications
    adopted_pets_list = []
    for application in adopted_applications:
        adopted_pets_list.append({
            'application': application,
            'pet': application.pet,
            'adoption_date': application.submitted_at,  # Or you might want to use review date
            'application_id': application.adopt_id
        })
    
    # If you want to get review details too:
    from Admin.models import Adoption_Review
    reviews = Adoption_Review.objects.filter(
        adoption__user=user,
        review_result='approved'
    ).select_related('adoption', 'pet')
    
    context = {
        "active_page": "adopted_pets",
        "user": user,
        "adopted_pets_list": adopted_pets_list,
        "adopted_applications_count": adopted_applications.count(),
        "reviews": reviews,  # Optional: if you want to show review comments
    }
    
    return render(request, 'main/adopted_pets.html', context)