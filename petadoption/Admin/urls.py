# Admin/urls.py
from django.urls import path
from . import views  # This imports from __init__.py
from .views import pending_applications, get_application_details, cancel_application, approve_application, reject_application

try:
    from User.views.logout_view import logout_user
except ImportError:
    def logout_user(request):
        from django.shortcuts import redirect
        request.session.flush()
        return redirect('login')

urlpatterns = [
    path('', views.login, name='login'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('add_user/', views.add_user, name='add_user'),
    path('add_pet/', views.add_pet, name='add_pet'),
    path('registered_pet/', views.registered_pet, name='registered_pet'),
    path('edit-pet/<int:pet_id>/', views.edit_pet, name='edit_pet'),
    path('get-pet-data/<int:pet_id>/', views.get_pet_data, name='get_pet_data'),
    path('get-pet-details/<int:pet_id>/', views.get_pet_details, name='get_pet_details'),
    path('manage_staff/', views.manage_staff, name='manage_staff'),
    path('get-staff-data/<int:user_id>/', views.get_staff_data, name='get_staff_data'),
    path('get-staff-details/<int:user_id>/', views.get_staff_details, name='get_staff_details'),
    path('update-staff/<int:user_id>/', views.update_staff, name='update_staff'),
    path('delete-staff/<int:user_id>/', views.delete_staff, name='delete_staff'),
    path('register/', views.register_user, name='register'),
    path('pending_applications/', views.pending_applications, name='pending_applications'),
    path('get-application-details/<int:application_id>/', views.get_application_details, name='get_application_details'),
    path('approve-application/<int:application_id>/', views.approve_application, name='approve_application'),
    path('reject-application/<int:application_id>/', views.reject_application, name='reject_application'),
    
    # NEW URLs for audit logs and profile management
    path('view-logs/', views.view_logs, name='view_logs'),
    path('export-logs/', views.export_logs, name='export_logs'),
    path('manage-profile/', views.manage_profile, name='manage_profile'),
    path('update-profile/', views.update_profile, name='update_profile'),
    path('export-reports/', views.export_reports, name='export_reports'),
    path('export-adoption-report/', views.export_adoption_report, name='export_adoption_report'),
    
    path('logout/', logout_user, name='admin_logout'),
]