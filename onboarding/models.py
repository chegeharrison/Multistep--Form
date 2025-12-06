from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    # Link this profile to the standard User model
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    
    # Step 2 Fields
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    yob = models.DateField(verbose_name="Date of Birth", blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    
    # Step 3 Fields
    profession = models.CharField(max_length=100, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s profile"

# --- SIGNALS ---
# These functions run automatically. 
# When a User is created in Step 1, we immediately create an empty Profile for them.

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.userprofile.save()