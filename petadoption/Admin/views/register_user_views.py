from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.db import IntegrityError
from Admin.models import User, Role

def register_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        first_name = request.POST.get('fname')
        last_name = request.POST.get('lname')
        email = request.POST.get('email')
        
        # validation
        errors = []

        if password != confirm_password:
            errors.append("Passwords do not match")
        
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long")
        
        if User.objects.filter(username=username).exists():
            errors.append("Username already exists")
        
        if User.objects.filter(user_email=email).exists():
            errors.append("Email already registered")
        
        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'main/register_user.html')
        
        try:
            try:
                user_role = Role.objects.get(role_id=1)  
            except Role.DoesNotExist:
                user_role = Role.objects.create(
                    role_id=1,
                    role_name="User"
                )
            
            new_user = User.objects.create(
                username=username,
                user_pass=make_password(password),
                user_email=email,
                user_fname=first_name,
                user_lname=last_name,
                is_active=True,
                role=user_role  
            )
            
            messages.success(request, "Registration successful! You can now login.")
            return redirect('login')
            
        except IntegrityError as e:
            messages.error(request, f"Registration failed: {str(e)}")
            return render(request, 'main/register_user.html')
        except Exception as e:
            messages.error(request, f"An error occurred: {str(e)}")
            return render(request, 'main/register_user.html')
    
    return render(request, 'main/register_user.html')