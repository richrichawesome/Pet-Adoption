from django.shortcuts import render, redirect
from Admin.models import User

def staff_dashboard(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    

    context = {
        "user": user,
        "active_page": "staff_dashboard",
    }
    
    return render(request, 'main/staff_dashboard.html', context)
