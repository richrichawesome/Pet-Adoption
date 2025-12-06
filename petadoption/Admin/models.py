from django.db import models
from django.contrib.auth.hashers import check_password
from django.utils.timezone import now  # Make sure this is imported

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
    registered_at = models.DateTimeField(auto_now_add=True)  # auto_now_add uses timezone-aware datetime automatically
    user = models.ForeignKey(User, on_delete=models.CASCADE)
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
    submitted_at = models.DateTimeField(auto_now_add=True)  # This automatically uses timezone-aware datetime
    updated_at = models.DateTimeField(auto_now=True)  # This too
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)
    
    def save(self, *args, **kwargs):
        # Update the save method
        if self.pk:
            orig = Adoption_Applicaiton.objects.get(pk=self.pk)
            if orig.adopt_status != self.adopt_status:
                # Use Django's timezone-aware now()
                self.updated_at = now()  # Use the imported now()
        super().save(*args, **kwargs)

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

# Add this to your models.py after the Adoption_Review model
class AuditLog(models.Model):
    log_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=255)  # e.g., "Login", "Add Pet", "Approve Application"
    description = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'audit_logs'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.action} - {self.user.username if self.user else 'System'} - {self.created_at}"