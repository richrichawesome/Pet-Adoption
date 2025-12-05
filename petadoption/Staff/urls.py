from django.urls import path
from . import views

try:
    from User.views.logout_view import logout_user
except ImportError:
    # Create a simple fallback function
    def logout_user(request):
        from django.shortcuts import redirect
        request.session.flush()
        return redirect('login')

urlpatterns = [
    path('staff_dashboard/',views.staff_dashboard,name='staff_dashboard'),
    path('logout/', logout_user, name='staff_logout'),
]