# Admin/urls.py
from django.urls import path
from . import views
from .views import pending_applications, get_application_details, cancel_application, approve_application, reject_application

# Import from audit_profile_views instead
from .views.audit_profile_views import (
    export_pet_pdf, 
    export_adoption_pdf, 
    export_audit_pdf,
    export_logs,
    view_logs,
    manage_profile,
    update_profile,
    export_reports,
    export_adoption_report
)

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
    
    # Audit logs and profile management URLs - now imported correctly
    path('view-logs/', view_logs, name='view_logs'),
    path('export-logs/', export_logs, name='export_logs'),
    path('manage-profile/', manage_profile, name='manage_profile'),
    path('update-profile/', update_profile, name='update_profile'),
    path('export-reports/', export_reports, name='export_reports'),
    path('export-adoption-report/', export_adoption_report, name='export_adoption_report'),
    
    # New PDF export URLs - now imported correctly
    path('export-pet-pdf/', export_pet_pdf, name='export_pet_pdf'),
    path('export-adoption-pdf/', export_adoption_pdf, name='export_adoption_pdf'),
    path('export-audit-pdf/', export_audit_pdf, name='export_audit_pdf'),
    path('logout/', logout_user, name='admin_logout'),
]