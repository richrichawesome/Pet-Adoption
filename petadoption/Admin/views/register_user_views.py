from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.db import IntegrityError
from Admin.models import User, Role
from Admin.utils import log_audit  # Import the audit logging function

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
            # Log failed registration attempt
            log_audit(None, "Failed Registration", 
                     f"Failed registration attempt for username: {username}, email: {email}", 
                     request)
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
            
            # Log successful registration
            log_audit(new_user, "Registration", 
                     f"New user registered: {username} ({first_name} {last_name})", 
                     request)
            
            messages.success(request, "Registration successful! You can now login.")
            return redirect('login')
            
        except IntegrityError as e:
            # Log registration error
            log_audit(None, "Registration Error", 
                     f"Registration failed for {username}: {str(e)}", 
                     request)
            messages.error(request, f"Registration failed: {str(e)}")
            return render(request, 'main/register_user.html')
        except Exception as e:
            # Log general error
            log_audit(None, "Registration Error", 
                     f"Error during registration for {username}: {str(e)}", 
                     request)
            messages.error(request, f"An error occurred: {str(e)}")
            return render(request, 'main/register_user.html')
    
    return render(request, 'main/register_user.html')