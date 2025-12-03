from django.contrib import admin
from django.utils.html import format_html
from .models import Role, User, Pet, Trait, Adoption_Applicaiton, Adoption_Review

@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('role_id', 'role_name')
    search_fields = ('role_name',)

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'username', 'user_fname', 'user_lname', 'role', 'is_active', 'created_at')
    search_fields = ('username', 'user_fname', 'user_lname')
    list_filter = ('role', 'is_active')
    ordering = ('user_id',)
    
    # Make the password field read-only (for security)
    readonly_fields = ('password_preview',)
    
    def password_preview(self, obj):
        if obj.user_pass:
            # Show masked password for security
            return "******** (hashed)"
        return "No password set"
    password_preview.short_description = "Password"

@admin.register(Trait)
class TraitAdmin(admin.ModelAdmin):
    list_display = ('trait_id', 'trait_name_with_emoji', 'trait_emoji')
    search_fields = ('trait_name',)
    ordering = ('trait_name',)
    
    def trait_name_with_emoji(self, obj):
        if obj.trait_emoji:
            return f"{obj.trait_emoji} {obj.trait_name}"
        return obj.trait_name
    trait_name_with_emoji.short_description = "Trait Name"

@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    list_display = ('pet_id', 'pet_name', 'pet_species', 'pet_breed', 'pet_age', 'pet_status', 'registered_at', 'registered_by', 'display_traits')
    search_fields = ('pet_name', 'pet_species', 'pet_breed')
    list_filter = ('pet_status', 'pet_species', 'registered_at', 'traits')
    ordering = ('-registered_at',)  # Show newest first
    filter_horizontal = ('traits',)
    readonly_fields = ('pet_image_preview', 'pet_med_history_preview')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('pet_name', 'pet_age', 'pet_species', 'pet_breed')
        }),
        ('Status & Ownership', {
            'fields': ('pet_status', 'user')
        }),
        ('Traits & Personality', {
            'fields': ('traits',)
        }),
        ('Images', {
            'fields': ('pet_image', 'pet_image_preview', 'pet_med_history', 'pet_med_history_preview')
        }),
    )
    
    def display_traits(self, obj):
        traits = obj.traits.all()[:3]
        if traits:
            return ", ".join([str(trait) for trait in traits])
        return "No traits"
    display_traits.short_description = "Traits"
    
    def registered_by(self, obj):
        return f"{obj.user.username} ({obj.user.user_fname} {obj.user.user_lname})"
    registered_by.short_description = "Registered By"
    
    def pet_image_preview(self, obj):
        if obj.pet_image:
            return format_html('<img src="{}" width="120" height="120" style="object-fit: cover;" />', obj.pet_image.url)
        return "No Image"
    pet_image_preview.short_description = "Pet Image Preview"
    
    def pet_med_history_preview(self, obj):
        if obj.pet_med_history:
            return format_html('<img src="{}" width="120" height="120" style="object-fit: cover;" />', obj.pet_med_history.url)
        return "No Medical History Image"
    pet_med_history_preview.short_description = "Medical History Preview"

@admin.register(Adoption_Applicaiton)
class AdoptionApplicationAdmin(admin.ModelAdmin):
    list_display = ('adopt_id', 'pet', 'applicant', 'adopt_status_badge', 'submitted_at')
    search_fields = ('pet__pet_name', 'user__username', 'user__user_fname', 'user__user_lname', 'home_environment')
    list_filter = ('adopt_status', 'submitted_at', 'pet__pet_species')
    ordering = ('-submitted_at',)
    readonly_fields = ('id_upload_preview', 'submitted_at')
    
    fieldsets = (
        ('Application Details', {
            'fields': ('user', 'pet')
        }),
        ('Questionnaire', {
            'fields': ('home_environment', 'experience_with_pets', 'reason_for_adoption')
        }),
        ('Documents & Status', {
            'fields': ('id_upload', 'id_upload_preview', 'adopt_status')
        }),
        ('Timestamps', {
            'fields': ('submitted_at',)
        }),
    )
    
    def applicant(self, obj):
        return f"{obj.user.user_fname} {obj.user.user_lname}"
    applicant.short_description = "Applicant"
    
    def adopt_status_badge(self, obj):
        colors = {
            'pending': 'orange',
            'approved': 'green',
            'rejected': 'red'
        }
        color = colors.get(obj.adopt_status, 'gray')
        return format_html(
            '<span style="color: white; background-color: {}; padding: 3px 10px; border-radius: 12px; font-weight: bold;">{}</span>',
            color, obj.adopt_status.upper()
        )
    adopt_status_badge.short_description = "Status"
    
    def id_upload_preview(self, obj):
        if obj.id_upload:
            return format_html(
                '<a href="{}" target="_blank">'
                '<img src="{}" width="150" style="border: 2px solid #ddd; border-radius: 5px;" />'
                '</a>',
                obj.id_upload.url, obj.id_upload.url
            )
        return "No ID Uploaded"
    id_upload_preview.short_description = "ID Upload Preview"
    
    # Add custom actions for bulk status updates
    actions = ['approve_applications', 'reject_applications', 'mark_as_pending']
    
    def approve_applications(self, request, queryset):
        count = queryset.update(adopt_status='approved')
        self.message_user(request, f"{count} application(s) approved successfully.")
    approve_applications.short_description = "Approve selected applications"
    
    def reject_applications(self, request, queryset):
        count = queryset.update(adopt_status='rejected')
        self.message_user(request, f"{count} application(s) rejected.")
    reject_applications.short_description = "Reject selected applications"
    
    def mark_as_pending(self, request, queryset):
        count = queryset.update(adopt_status='pending')
        self.message_user(request, f"{count} application(s) marked as pending.")
    mark_as_pending.short_description = "Mark selected as pending"

@admin.register(Adoption_Review)
class AdoptionReviewAdmin(admin.ModelAdmin):
    list_display = ('review_id', 'adoption_application_link', 'pet', 'review_result_badge', 'reviewed_at')
    search_fields = ('adoption__pet__pet_name', 'review_content', 'adoption__user__username')
    list_filter = ('review_result', 'reviewed_at', 'adoption__adopt_status')
    ordering = ('-reviewed_at',)
    readonly_fields = ('reviewed_at',)
    
    fieldsets = (
        ('Review Details', {
            'fields': ('adoption', 'pet', 'review_content', 'review_result')
        }),
        ('Timestamps', {
            'fields': ('reviewed_at',)
        }),
    )
    
    def adoption_application_link(self, obj):
        return format_html(
            '<a href="/admin/Admin/adoption_applicaiton/{}/change/">Application #{}</a>',
            obj.adoption.adopt_id, obj.adoption.adopt_id
        )
    adoption_application_link.short_description = "Application"
    
    def review_result_badge(self, obj):
        color = 'green' if obj.review_result == 'approved' else 'red'
        return format_html(
            '<span style="color: white; background-color: {}; padding: 3px 10px; border-radius: 12px; font-weight: bold;">{}</span>',
            color, obj.review_result.upper()
        )
    review_result_badge.short_description = "Result"

# Optional: Customize admin site
admin.site.site_header = "Pet Adoption System Admin"
admin.site.site_title = "Pet Adoption Admin"
admin.site.index_title = "Dashboard"

# Optional: Create an inline for AdoptionReview in Adoption_Applicaiton
class AdoptionReviewInline(admin.TabularInline):
    model = Adoption_Review
    extra = 0
    max_num = 1  # Only one review per application
    readonly_fields = ('reviewed_at',)
    can_delete = False
    
    def has_add_permission(self, request, obj=None):
        # Only allow adding if no review exists
        if obj and hasattr(obj, 'adoption_review'):
            return False
        return True

# Add inline to AdoptionApplicationAdmin
AdoptionApplicationAdmin.inlines = [AdoptionReviewInline]

# Optional: Create an inline for Adoption_Applicaiton in Pet
class AdoptionApplicationInline(admin.TabularInline):
    model = Adoption_Applicaiton
    extra = 0
    readonly_fields = ('submitted_at', 'adopt_status_badge')
    fields = ('user', 'home_environment_preview', 'adopt_status_badge', 'submitted_at')
    can_delete = False
    
    def home_environment_preview(self, obj):
        return obj.home_environment[:50] + "..." if len(obj.home_environment) > 50 else obj.home_environment
    home_environment_preview.short_description = "Home Environment"
    
    def adopt_status_badge(self, obj):
        colors = {
            'pending': 'orange',
            'approved': 'green',
            'rejected': 'red'
        }
        color = colors.get(obj.adopt_status, 'gray')
        return format_html(
            '<span style="color: white; background-color: {}; padding: 2px 8px; border-radius: 10px; font-size: 11px;">{}</span>',
            color, obj.adopt_status.upper()
        )
    adopt_status_badge.short_description = "Status"

PetAdmin.inlines = [AdoptionApplicationInline]