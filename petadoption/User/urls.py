from django.urls import path
from . import views
from .views import applications_tracking_views

try:
    from .views.logout_view import logout_user
except ImportError:
    # Create a simple fallback function
    def logout_user(request):
        from django.shortcuts import redirect
        request.session.flush()
        return redirect('login')

urlpatterns = [
    path('adoption-page/', views.adoption_page, name='adoption_page'),
    path('adopt-pet/<int:pet_id>/', views.adopt_pet, name='adopt_pet'),  # Legacy
    path('submit-adoption-application/<int:pet_id>/', views.submit_adoption_application, name='submit_adoption_application'),
    path('adopted-pets/', views.adopted_pets, name='adopted_pets'),
    path('my-applications/', applications_tracking_views.my_applications, name='my_applications'),
    path('withdraw-application/<int:application_id>/', 
         applications_tracking_views.withdraw_application, 
         name='withdraw_application'),
    path('logout/', logout_user, name='user_logout'),
]


