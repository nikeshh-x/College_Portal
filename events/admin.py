from django.contrib import admin
from .models import EventCategory, Event, EventRegistration, EventGallery

@admin.register(EventCategory)
class EventCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'icon', 'color']
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'start_date', 'status', 'is_featured']
    list_filter = ['category', 'status', 'is_featured', 'start_date']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'start_date'

@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ['event', 'user', 'registered_at', 'attended', 'rating']
    list_filter = ['attended', 'event']
    search_fields = ['user__username', 'event__title']

@admin.register(EventGallery)
class EventGalleryAdmin(admin.ModelAdmin):
    list_display = ['event', 'caption', 'uploaded_at']
    list_filter = ['event']