from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Notice, NoticeCategory

# Create your views here.

def notice_list(request):
  category_slug = request.GET.get('category')
  priority = request.GET.get('priority')
  search_query = request.GET.get('q')

  # Base Queryset(Active Matra)
  notices = Notice.objects.filter(is_active=True)

  if category_slug:
    notices = notices.filter(category__slug=category_slug)
  if priority:
    notices = notices.filter(priority=priority)
  if search_query:
    notices = notices.filter(
      Q(title__icontains=search_query) | Q(description__icontains=search_query)
    )

  categories = NoticeCategory.objects.all()

  paginator = Paginator(notices, 10)
  page_number = request.GET.get('page')
  page_obj = paginator.get_page(page_number)

  context = {
    'page_obj': page_obj,
    'categories': categories,
    'selected_category': category_slug,
    'selected_priority': priority,
    'search_query': search_query,
  }
  return render(request, 'notices/notice_list.html', context)

def notice_detail(request, slug):
  notice = get_object_or_404(Notice, slug=slug,  is_active=True)

  # Increaement view Count
  notice.views += 1
  notice.save(update_fields=['views'])

  # Get Related Notice
  related_notices = Notice.objects.filter(
    category=notice.category,
    is_active = True
  ).exclude(id=notice.id)[:3]

  context = {
    'notice':notice,
    'related_notices':related_notices,
  }
  return render(request, 'notices/notice_detail.html', context)