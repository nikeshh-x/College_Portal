from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# Create your models here.
class NoticeCategory(models.Model):
  name = models.CharField(max_length=100)
  slug = models.SlugField(unique=True)
  icon = models.CharField(max_length=50, default='fa-bell')
  color = models.CharField(max_length=20, default='indigo')

  class Meta:
    verbose_name_plural = "Notice Categories"
    ordering = ['name']

  def __str__(self):
    return self.name
  
class Notice(models.Model):
  PRIORITY_CHOICES = [
    ('low', 'Low'),
    ('medium', 'Medium'),
    ('high', 'High'),
    ('urgent', 'Urgent'),
  ]

  title = models.CharField(max_length=200)
  slug = models.SlugField(unique=True, blank=True)
  category = models.ForeignKey(NoticeCategory, on_delete=models.SET_NULL, null=True, related_name='notices')
  description = models.TextField()
  priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
  attachment = models.FileField(upload_to='notices/attachments', blank=True, null=True)

  created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='notices')
  created_at = models.DateTimeField(default=timezone.now)
  updated_at = models.DateTimeField(auto_now=True)

  is_active = models.BooleanField(default=True)
  is_pinned = models.BooleanField(default=False)
  expires_at = models.DateTimeField(null=True, blank=True)

  views = models.IntegerField(default=0)

  class Meta:
    ordering = [
      '-is_pinned', '-created_at'
    ]
    indexes = [
      models.Index(fields=['-created_at']),
      models.Index(fields=['-is_active']),
    ]
  def __str__(self):
    return self.title

  def is_expired(self):
    if self.expires_at:
      return timezone.now() > self.expires_at
    return False