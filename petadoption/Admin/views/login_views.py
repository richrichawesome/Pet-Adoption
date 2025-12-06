from django.shortcuts import render, redirect
from django.contrib import messages
from ..models import User
from django.contrib.auth.hashers import check_password
from Admin.utils import log_audit

def login(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            messages.error(request, "User doesn't exist.")
            return render(request, 'main/login.html')
        
        if (password, user.user_pass):
            if user.is_active:
                request.session['user_id'] = user.pk
                request.session['username'] = user.username
                request.session['role_id'] = user.role.role_id
                request.session['role_name'] = user.role.role_name
                role_id = user.role.role_id

                log_audit(user, "Login", f"User logged in successfully from IP: {request.META.get('REMOTE_ADDR')}", request)

                if role_id == 3:
                    return redirect('admin_dashboard') 

                elif role_id == 1:
                    return redirect('adoption_page')
                
                elif role_id == 2:
                    return redirect('staff_dashboard')       
        else:
            messages.error(request, "Incorrect password.")
            return render(request, 'main/login.html')  
    return render(request, 'main/login.html')