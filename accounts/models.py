from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

# Create your models here.

class UserProfile(models.Model):
  USER_TYPE_CHOICES = [
    ('student', "Student"),
    ('teacher', "Teacher"),
    ('parent', "Parent"),
    ('admin', "Admin"),
  ]

  user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
  user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES, default='student')
  phone = models.CharField(max_length=10, blank=True)
  address = models.TextField(blank=True)
  date_of_birth = models.DateField(null=True, blank=True)
  profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
  bio = models.TextField(blank=True, max_length=500)

  city = models.CharField(max_length=100, blank=True)
  state = models.CharField(max_length=100, blank=True)
  country = models.CharField(max_length=100, blank=True, default='Nepal')
  postal_code = models.CharField(max_length=20, blank=True)

  facebook = models.URLField(blank=True)
  twitter = models.URLField(blank=True)
  linkedin = models.URLField(blank=True)

  created_at = models.DateTimeField(auto_now_add=True)
  updated_at = models.DateTimeField(auto_now=True)

  def __str__(self):
    return f"{self.user.username} - {self.user_type}"
  
  class Meta:
    verbose_name = "User Profile"
    verbose_name_plural = "User Profiles"

# Signal to automatically create profile when user is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
  if created:
    UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
  instance.profile.save()