# Admin/forms.py or create a new forms.py in your app
from django import forms
from Admin.models import Adoption_Applicaiton

class AdoptionApplicationForm(forms.ModelForm):
    class Meta:
        model = Adoption_Applicaiton
        fields = ['home_environment', 'experience_with_pets', 'reason_for_adoption', 'id_upload']
        widgets = {
            'home_environment': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Describe your home environment (e.g., apartment/house, yard size, other pets, etc.)'
            }),
            'experience_with_pets': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Describe your experience with pets'
            }),
            'reason_for_adoption': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Why do you want to adopt this pet?'
            }),
        }