from django.urls import path
from . import views

app_name = 'events'

urlpatterns = [
  path('', views.event_list, name='list'),
  path('my-events/', views.my_events, name='my_events'),
  path('calendar/', views.event_calendar, name='calendar'),
  path('<slug:slug>/', views.event_detail, name='detail'),
  path('register/<int:event_id>/', views.register_event, name='register'),
  path('unregister/<int:event_id>/', views.unregister_event, name='unregister'),
]