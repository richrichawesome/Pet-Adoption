from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from ..models import User, Role
from Admin.utils import log_audit

def add_user(request):
    user_id = request.session.get('user_id')
    
    if not user_id:
        return redirect('login')
    
    try:
        current_user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        first_name = request.POST.get('first-name')
        last_name = request.POST.get('last-name')
        
        # validate
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists!")
            return redirect('add_user')
        
        if User.objects.filter(user_email=email).exists():
            messages.error(request, "Email already exists!")
            return redirect('add_user')
        
        # get role id==2 staff role id
        try:
            staff_role = Role.objects.get(role_id=2)
        except Role.DoesNotExist:
            #create Staff role if it doesn't exist
            staff_role = Role.objects.create(
                role_name="Staff"
            )
        
        try:
            new_user = User.objects.create(
                username=username,
                user_pass=make_password(password),  # hash pass
                user_email=email,
                user_fname=first_name,
                user_lname=last_name,
                role=staff_role  #assign matic ni staff role after admin register
            )
            log_audit(
                current_user,
                "Add Staff",
                f"Added new staff member: {new_user.username} ({new_user.user_fname} {new_user.user_lname})",
                request
            )
            messages.success(request, f"Staff member {username} added successfully!")
            return redirect('add_user')
        except Exception as e:
            log_audit(
                current_user,
                "Add Staff Error",
                f"Failed to add staff member: {str(e)}",
                request
            )
            messages.error(request, f"Error adding user: {str(e)}")
    
    return render(request, 'main/add_user.html', {
        "user": current_user,
        "active_page": "add_user"
    })