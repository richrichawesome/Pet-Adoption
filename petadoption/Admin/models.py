from django.db import models
from django.contrib.auth.hashers import check_password

class Role(models.Model):
    role_id = models.AutoField(primary_key=True)
    role_name = models.CharField(max_length=255)

    def __str__(self):
        return self.role_name


class User(models.Model):
    user_id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=255, unique=True)
    user_pass = models.CharField(max_length=255)
    user_email = models.CharField(max_length=255)
    user_fname = models.CharField(max_length=255)
    user_lname = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    role = models.ForeignKey(Role, on_delete=models.CASCADE) #role foreign key

    def __str__(self):
        return self.username
    
    def check_password(self, raw_password):
        return check_password(raw_password, self.user_pass)
    
class Trait(models.Model):
    trait_id = models.AutoField(primary_key=True)
    trait_name = models.CharField(max_length=50)
    trait_emoji = models.CharField(max_length=5, blank=True)  

    def __str__(self):
        if self.trait_emoji:
            return f"{self.trait_emoji} {self.trait_name}"
        return self.trait_name
    
class Pet(models.Model):
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('adopted', 'Adopted'),
    ]
    pet_id = models.AutoField(primary_key=True)
    pet_name = models.CharField(max_length=16)
    pet_age = models.IntegerField()
    pet_species = models.CharField(max_length=16)
    pet_breed = models.CharField(max_length=16)
    pet_med_history = models.ImageField(upload_to='pet_med_history/', null=True, blank=True)
    pet_image = models.ImageField(upload_to='pet_image/', null=True, blank=True)
    pet_status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='available')
    registered_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE) #user fk
    traits = models.ManyToManyField(Trait, blank=True)

    def __str__(self):
        return self.pet_name

class Adoption_Applicaiton(models.Model):
    adopt_id = models.AutoField(primary_key=True)
    home_environment = models.CharField(max_length=255)
    experience_with_pets = models.CharField(max_length=255)
    reason_for_adoption = models.CharField(max_length=255)
    id_upload = models.ImageField(upload_to='adoption_ids/')
    adopt_status = models.CharField(max_length=50, default='pending', choices=[
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ])
    submitted_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE) #user fk
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE) #pet fk

class Adoption_Review(models.Model):
    review_id = models.AutoField(primary_key=True)
    review_content = models.CharField(max_length=500)
    review_result = models.CharField(max_length=50, choices=[
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ])
    reviewed_at = models.DateTimeField(auto_now_add=True)
    adoption = models.ForeignKey(Adoption_Applicaiton, on_delete=models.CASCADE) #adopt fk
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE) #pet fk
