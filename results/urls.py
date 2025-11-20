from django.urls import path
from . import views

app_name = 'results'

urlpatterns = [
    path('', views.result_list, name='list'),
    path('my-results/', views.student_result, name='my_results'),
    path('exam/<int:exam_id>/', views.exam_results, name='exam_results'),
    path('exam/<int:exam_id>/student/<int:student_id>/', views.student_detail_result, name='student_detail'),
]