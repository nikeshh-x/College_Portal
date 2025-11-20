from django.contrib import admin
from .models import NoticeCategory, Notice
# Register your models here.

@admin.register(NoticeCategory)
class NoticeCategoryAdmin(admin.ModelAdmin):
  list_display = ['name', 'slug', 'icon', 'color']
  prepopulated_fields = {'slug':('name',)}

@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
  list_display = ['title', 'category', 'priority', 'is_active', 'is_pinned', 'created_at']
  list_filter = ['category', 'priority', 'is_active', 'is_pinned', 'created_at']
  search_fields = ['title', 'description']
  prepopulated_fields = {'slug':('title',)}
  date_hierarchy = 'created_at'
