from django.contrib import admin
from .models import Class, Subject, Exam, Student, Result
# Register your models here.

@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
  list_display = ['name', 'section', 'academic_year']
  list_filter = ['academic_year']
  search_fields = ['name', 'section']

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
  list_display = ['name', 'code', 'total_marks', 'pass_marks']
  search_fields = ['name', 'code']

@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
  list_display = ['name', 'exam_type', 'class_name', 'start_date', 'is_published']
  list_filter = ['exam_type','is_published', 'academic_year'] 
  search_fields = ['name']

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
  list_display = ['roll_number', 'user', 'class_name', 'parent_name']
  search_fields = ['roll_number', 'user__username', 'user__first_name', 'user__last_name']
  list_filter = ['class_name']

@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
  list_display = ['student', 'exam', 'subject', 'marks_obtained', 'total_marks', 'grade']
  list_filter = ['exam', 'subject', 'grade']
  search_fields = ['student__roll_number', 'student__user_user__username']