from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator

# Create your models here.
class EventCategory(models.Model):
  name = models.CharField(max_length=100)
  slug = models.SlugField(unique=True)
  icon = models.CharField(max_length=50, default='fa-calendar')
  color = models.CharField(max_length=20, default='purple')

  class Meta:
    verbose_name_plural = "Event Categories"
    ordering = ['name']

  def __str__(self):
    return self.name

class Event(models.Model):
  STATUS_CHOICE = [
    ('upcoming', 'Upcoming'),
    ('ongoing', 'Ongoing'),
    ('completed', 'Completed'),
    ('cancelled', 'Cancelled'),
  ]

  title = models.CharField(max_length=200)
  slug = models.SlugField(unique=True, blank=True)
  category = models.ForeignKey(EventCategory, on_delete=models.SET_NULL, null=True, related_name='events')
  description = models.TextField()

  venue = models.CharField(max_length=200)
  start_date = models.DateTimeField()
  end_date = models.DateTimeField()

  organizer = models.CharField(max_length=100)
  contact_email = models.EmailField(blank=True)
  contact_phone = models.CharField(max_length=20, blank=True)

  image = models.ImageField(upload_to='events/images', blank=True, null=True)
  max_participants = models.IntegerField(null=True, blank=True)

  status = models.CharField(max_length=20, choices=STATUS_CHOICE, default='upcoming')
  is_featured = models.BooleanField(default=False)

  created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='events')
  created_at = models.DateTimeField(auto_now_add=True)
  updated_at = models.DateTimeField(auto_now=True)

  class Meta:
    ordering = ['-start_date']
    indexes = [
      models.Index(fields=['-start_date']),
      models.Index(fields=['status'],)
    ]

  def __str__(self):
    return self.title

  def is_upcomming(self):
    return self.start_date > timezone.now()
  
  def is_ongoing(self):
    return self.start_date <= timezone.now() <= self.end_date
  
  def is_completed(self):
    return self.end_date < timezone.now()

  def update_status(self):
    if self.is_ongoing():
      self.status = 'ongoing'
    elif self.is_completed():
      self.status = 'completed'
    else:
      self.status = 'upcomming'
    self.save()

class EventRegistration(models.Model):
  event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registration')
  user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='event_registrations')
  registered_at = models.DateTimeField(auto_now_add=True)
  attended = models.BooleanField(default=False)
  feedback = models.TextField(blank=True)
  rating = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)])

  class Meta:
    unique_together = ['event', 'user']
    ordering = ['-registered_at']
  
  def __str__(self):
    return f"{self.user.username} - {self.event.title}"

class EventGallery(models.Model):
  event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='gallery')
  image = models.ImageField(upload_to='events/gallery/')
  caption = models.CharField(max_length=200, blank=True)
  uploaded_at = models.DateTimeField(auto_now_add=True)

  class Meta:
    verbose_name_plural =  "Event Galleries"
    ordering =  ['-uploaded_at'] 

  def __str__(self):
    return f"{self.event.title} - Gallery Image"