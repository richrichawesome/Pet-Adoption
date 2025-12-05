"""
URL configuration for petadoption project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from Admin import views as admin_views
from django.conf import settings
from django.conf.urls.static import static

def logout_view(request):
    """Simple logout that redirects to login page"""
    request.session.flush()
    # Try redirecting to Admin's login (which might be at root '/')
    return redirect('/')


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('Admin.urls')),
    path('user/', include('User.urls')),
    path('staff/', include('Staff.urls')),
    path('logout/', logout_view, name='logout'),
    path('get-pet-details/<int:pet_id>/', admin_views.get_pet_details, name='get_pet_details'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
