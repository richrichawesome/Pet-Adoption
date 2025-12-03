from django.urls import path
from . import views

urlpatterns = [
    path('adoption-page/', views.adoption_page, name='adoption_page'),
    path('adopt-pet/<int:pet_id>/', views.adopt_pet, name='adopt_pet'),  # Legacy
    path('submit-adoption-application/<int:pet_id>/', views.submit_adoption_application, name='submit_adoption_application'),
    path('adopted-pets/', views.adopted_pets, name='adopted_pets'),
]


