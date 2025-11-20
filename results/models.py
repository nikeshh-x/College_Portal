from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

# Create your models here.

class Class(models.Model):
  name = models.CharField(max_length=50)
  section = models.CharField(max_length=10, blank=True)
  academic_year = models.CharField(max_length=20)

  class Meta:
    verbose_name_plural = "Classes"
    ordering = ['name', 'section']

  def __str__(self):
    if self.section:
      return f"{self.name} - {self.section}"
    return self.name
  
class Subject(models.Model):
  name = models.CharField(max_length=100)
  code = models.CharField(max_length=20, unique=True)
  classes = models.ManyToManyField(Class, related_name='subjects')
  total_marks = models.IntegerField(default=100)
  pass_marks = models.IntegerField(default=40)

  class Meta:
    ordering = ['name']
  
  def __str__(self):
    return f"{self.name} ({self.code})"
  
class Exam(models.Model):
  EXAM_TYPES = [
    ('midterm', 'Mid Term'),
    ('final', 'Final'),
    ('perboard', 'Pre-Board'),
  ]

  name = models.CharField(max_length=100)
  exam_type = models.CharField(max_length=20, choices=EXAM_TYPES)
  class_name = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='exams')
  start_date = models.DateField()
  end_date = models.DateField()
  academic_year = models.CharField(max_length=20)

  is_published = models.BooleanField(default=False)
  published_at = models.DateTimeField(null=True, blank=True)

  class Meta:
    ordering = ['-start_date']
  
  def __str__(self):
    return f"{self.name} - {self.class_name}"

class Student(models.Model):
  user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
  roll_number = models.CharField(max_length=50, unique=True)
  class_name = models.ForeignKey(Class, on_delete=models.SET_NULL, null=True, related_name='students')
  date_of_birth = models.DateField()
  parent_name = models.CharField(max_length=100)
  parent_phone = models.CharField(max_length=10)
  parent_email = models.EmailField(blank=True)
  address = models.TextField()
  profile_picture = models.ImageField(upload_to='students/profiles', blank=True, null=True)

  class Meta:
    ordering = ['roll_number']

  def __str__(self):
    return f"{self.roll_number} - {self.user.get_full_name()}"
    if not full_name:  # fallback if first_name/last_name are empty
      full_name = self.user.username
      return f"{self.roll_number} - {full_name}"
  
class Result(models.Model):
  GRADE_CHOICES = [
    ('A+', 'A+ (Outstanding)'),
    ('A', 'A (Excellent)'),
    ('B+', 'B+ (Very Good)'),
    ('B', 'B (Good)'),
    ('C+', 'C+ (Satisfactory)'),
    ('C', 'C (Acceptable)'),
    ('D', 'D (Partially Acceptable)'),
    ('F', 'F (Insufficient)'),
  ]

  student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='results')
  exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='results')
  subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='results')

  marks_obtained = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0)])
  total_marks = models.IntegerField()
  grade = models.CharField(max_length=2, choices=GRADE_CHOICES, blank=True)
  remarks = models.TextField(blank=True)

  is_absent = models.BooleanField(default=False)

  created_at = models.DateTimeField(auto_now_add=True)
  updated_at = models.DateTimeField(auto_now=True)

  class Meta:
    unique_together = ['student', 'exam', 'subject']
    ordering = ['exam', 'student', 'subject'] 
  
  def __str__(self):
    return f"{self.student.roll_number} - {self.exam.name} - {self.subject.code}"
  
  def percentage(self):
    if self.total_marks > 0:
      return(float(self.marks_obtained) / self.total_marks) * 100
    return 0
  
  def is_passed(self):
    return self.marks_obtained >= self.subject.pass_marks
  
  def save(self, *args, **kwargs):
    percentage = self.percentage()
    if percentage >= 90:
      self.grade = 'A+'
    elif percentage >= 80:
      self.grade = 'A'
    elif percentage >= 70:
      self.grade = 'B+'
    elif percentage >= 60:
      self.grade = 'B'
    elif percentage >= 50:
      self.grade = 'C+'
    elif percentage >= 40:
      self.grade = 'C'
    elif percentage >= 33:
      self.grade = 'D'
    else:
      self.grade = 'F'

    super().save(*args, **kwargs)