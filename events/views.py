from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.utils import timezone
from .models import Event, EventCategory,EventGallery,EventRegistration
# Create your views here.

def event_list(request):
  category_slug = request.GET.get('category')
  status = request.GET.get('status')
  search_query = request.GET.get('q')

  events = Event.objects.all()

  if category_slug:
    events = events.filter(category__slug=category_slug)
  if status:
    events = events.filter(status=status)  
  if search_query:
    events = events.filter(
      Q(title__icontains=search_query) |
      Q(description__icontains=search_query) |
      Q(venue__icontains=search_query)
    )

  categories = EventCategory.objects.all()

  events = events.annotate(registration_count=Count('registration'))

  featured_events = events.filter(is_featured=True)[:3]
  regular_events = events.filter(is_featured=False)

  context = {
    'events': regular_events,
    'featured_events': featured_events,
    'categories': categories,
    'selected_category': category_slug,
    'selected_status': status,
    'search_query': search_query,
  }
  return render(request, 'events/event_list.html', context)

def event_detail(request, slug):
  event = get_object_or_404(Event, slug=slug)

  is_registered = False
  user_registration = None
  if request.user.is_authenticated:
    try:
      user_registration = EventRegistration.objects.get(event=event, user=request.user)
      is_registered = True
    except EventRegistration.DoesNotExist:
      pass
  
  registration_count = event.registration.count()

  is_full = False
  if event.max_participants:
    is_full = registration_count >= event.max_participants
  
  gallery = event.gallery.all()[:6]

  similar_events = Event.objects.filter(
    category = event.category
  ).exclude(id=event.id)[:3]

  context = {
    'event':event,
    'is_registered':is_registered,
    'user_registration':user_registration,
    'registration_count':registration_count,
    'is_full':is_full,
    'gallery':gallery,
    'similar_events':similar_events,
  }
  return render(request, 'events/event_detail.html', context)

@login_required
def register_event(request, event_id):
  event = get_object_or_404(Event, id=event_id)

  if event.status != 'upcoming':
    messages.error(request, "Registration is not available for this event.")
    return redirect('events:detail', slug=event.slug)
  
  if EventRegistration.objects.filter(event=event, user=request.user).exists():
    messages.warning(request, "You are already registered for this event.")
    return redirect('events:deatil', slug=event.slug)
  
  if event.max_participants:
    registration_count = event.registration.count()
    if registration_count >= event.max_participants:
      messages.error(request, "This event is full. Registration is closed.")
      return redirect('events:detail', slug=event.slug)
  
  EventRegistration.objects.create(event=event, user=request.user)
  messages.success(request, f"Successfully registered for {event.title}!")

  return redirect('events:detail', slug=event.slug)

@login_required
def unregister_event(request, event_id):
  event = get_object_or_404(Event, id=event_id)

  try:
    registration = EventRegistration.objects.get(event=event, user=request.user)
    registration.delete()
    messages.success(request, f"Successfully unregistered from {event.title}.")
  except EventRegistration.DoesNotExist:
    messages.error(request, 'You are not registered for this event.')
  
  return redirect('events:detail', slug=event.slug)

@login_required
def my_events(request):
  registrations = EventRegistration.objects.filter(user=request.user).select_related('event').order_by('-registered_at')

  upcomming_registrations = [r for r in registrations if r.event.status == 'upcomming']
  ongoing_registrations = [r for r in registrations if r.event.status == 'ongoing']
  complted_registrations = [r for r in registrations if r.event.status == 'completed']

  context = {
    'upcomming_registrations':upcomming_registrations,
    'complted_registrations':complted_registrations,
    'ongoing_registrations':ongoing_registrations,
  }

  return render(request, 'events/my_events.html', context)

def event_calendar(request):
  # Get current month and year
  from datetime import datetime
  
  year = request.GET.get('year', datetime.now().year)
  month = request.GET.get('month', datetime.now().month)
  
  # Get events for the month
  events = Event.objects.filter(
    start_date__year=year,
    start_date__month=month
  )
  
  context = {
    'events': events,
    'year': year,
    'month': month,
  }
  
  return render(request, 'events/event_calendar.html', context)