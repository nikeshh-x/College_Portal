from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Sum, Count, Q
from django.contrib import messages
from .models import Result, Exam, Student, Class, Subject

def result_list(request):
    """Public view to show published exams"""
    # Get filter parameters
    class_id = request.GET.get('class')
    exam_type = request.GET.get('exam_type')
    academic_year = request.GET.get('year')
    
    # Base queryset - only published exams
    exams = Exam.objects.filter(is_published=True)
    
    # Apply filters
    if class_id:
        exams = exams.filter(class_name_id=class_id)
    
    if exam_type:
        exams = exams.filter(exam_type=exam_type)
    
    if academic_year:
        exams = exams.filter(academic_year=academic_year)
    
    # Get all classes and years for filters
    classes = Class.objects.all()
    years = Exam.objects.values_list('academic_year', flat=True).distinct()
    context = {
        'exams': exams,
        'classes': classes,
        'years': years,
        'selected_class': class_id,
        'selected_exam_type': exam_type,
        'selected_year': academic_year,
    }
    
    return render(request, 'results/result_list.html', context)


@login_required
def student_result(request):
    """View for logged-in students to see their results"""
    try:
        student = request.user.student_profile
    except:
        messages.error(request, 'No student profile found for your account.')
        return redirect('core:home')
    
    # Get all results for this student
    results = Result.objects.filter(student=student).select_related('exam', 'subject')
    
    # Group results by exam
    exams_with_results = {}
    for result in results:
        exam_name = result.exam.name
        if exam_name not in exams_with_results:
            exams_with_results[exam_name] = {
                'exam': result.exam,
                'results': [],
                'total_marks': 0,
                'obtained_marks': 0,
                'percentage': 0,
                'subjects_count': 0,
            }
        
        exams_with_results[exam_name]['results'].append(result)
        exams_with_results[exam_name]['total_marks'] += result.total_marks
        exams_with_results[exam_name]['obtained_marks'] += float(result.marks_obtained)
        exams_with_results[exam_name]['subjects_count'] += 1
    
    # Calculate percentages
    for exam_data in exams_with_results.values():
        if exam_data['total_marks'] > 0:
            exam_data['percentage'] = (exam_data['obtained_marks'] / exam_data['total_marks']) * 100
    
    context = {
        'student': student,
        'exams_with_results': exams_with_results,
    }
    
    return render(request, 'results/student_result.html', context)


def exam_results(request, exam_id):
    """View to show results for a specific exam"""
    exam = get_object_or_404(Exam, id=exam_id, is_published=True)
    
    # Get search parameter
    search_query = request.GET.get('q')
    
    # Get all students with results for this exam
    results = Result.objects.filter(exam=exam).select_related('student', 'subject')
    
    if search_query:
        results = results.filter(
            Q(student__roll_number__icontains=search_query) |
            Q(student__user__first_name__icontains=search_query) |
            Q(student__user__last_name__icontains=search_query)
        )
    
    # Group results by student
    students_results = {}
    for result in results:
        student = result.student
        if student.id not in students_results:
            students_results[student.id] = {
                'student': student,
                'results': [],
                'total_marks': 0,
                'obtained_marks': 0,
                'percentage': 0,
                'all_passed': True,
            }
        
        students_results[student.id]['results'].append(result)
        students_results[student.id]['total_marks'] += result.total_marks
        students_results[student.id]['obtained_marks'] += float(result.marks_obtained)
        
        if not result.is_passed():
            students_results[student.id]['all_passed'] = False
    
    # Calculate percentages and sort
    for student_data in students_results.values():
        if student_data['total_marks'] > 0:
            student_data['percentage'] = (student_data['obtained_marks'] / student_data['total_marks']) * 100
    
    # Sort by percentage (descending)
    students_results_list = sorted(
        students_results.values(),
        key=lambda x: x['percentage'],
        reverse=True
    )
    
    # Add rank
    for idx, student_data in enumerate(students_results_list, 1):
        student_data['rank'] = idx
    
    # Calculate exam statistics
    total_students = len(students_results_list)
    passed_students = sum(1 for s in students_results_list if s['all_passed'])
    failed_students = total_students - passed_students
    
    avg_percentage = sum(s['percentage'] for s in students_results_list) / total_students if total_students > 0 else 0
    
    context = {
        'exam': exam,
        'students_results': students_results_list,
        'search_query': search_query,
        'stats': {
            'total_students': total_students,
            'passed_students': passed_students,
            'failed_students': failed_students,
            'pass_percentage': (passed_students / total_students * 100) if total_students > 0 else 0,
            'average_percentage': avg_percentage,
        }
    }
    
    return render(request, 'results/exam_results.html', context)


def student_detail_result(request, exam_id, student_id):
    """Detailed result view for a specific student in a specific exam"""
    exam = get_object_or_404(Exam, id=exam_id, is_published=True)
    student = get_object_or_404(Student, id=student_id)
    
    # Get all results for this student in this exam
    results = Result.objects.filter(
        exam=exam,
        student=student
    ).select_related('subject')
    
    # Calculate totals
    total_marks = sum(r.total_marks for r in results)
    obtained_marks = sum(float(r.marks_obtained) for r in results)
    percentage = (obtained_marks / total_marks * 100) if total_marks > 0 else 0
    
    # Check if all subjects passed
    all_passed = all(r.is_passed() for r in results)
    
    # Get student's rank
    all_students = Result.objects.filter(exam=exam).values('student').distinct()
    student_percentages = []
    
    for s in all_students:
        student_results = Result.objects.filter(exam=exam, student_id=s['student'])
        s_total = sum(r.total_marks for r in student_results)
        s_obtained = sum(float(r.marks_obtained) for r in student_results)
        s_percentage = (s_obtained / s_total * 100) if s_total > 0 else 0
        student_percentages.append({
            'student_id': s['student'],
            'percentage': s_percentage
        })
    
    student_percentages.sort(key=lambda x: x['percentage'], reverse=True)
    rank = next((idx + 1 for idx, s in enumerate(student_percentages) if s['student_id'] == student.id), None)
    
    context = {
        'exam': exam,
        'student': student,
        'results': results,
        'total_marks': total_marks,
        'obtained_marks': obtained_marks,
        'percentage': percentage,
        'all_passed': all_passed,
        'rank': rank,
        'total_students': len(student_percentages),
    }
    
    return render(request, 'results/student_detail_result.html', context)