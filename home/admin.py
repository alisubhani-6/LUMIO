from django.contrib import admin
from .models import FreeLessonBooking, TutorApplication


@admin.register(FreeLessonBooking)
class FreeLessonBookingAdmin(admin.ModelAdmin):
    list_display = (
        'reference_code',
        'student_name',
        'subject',
        'grade_level',
        'preferred_days',
        'preferred_time',
        'phone',
        'status',
        'created_at',
    )
    list_filter = ('status', 'subject', 'curriculum', 'booked_by', 'tutor_preference', 'created_at')
    search_fields = ('student_name', 'parent_name', 'email', 'phone', 'learning_goals')
    list_editable = ('status',)
    readonly_fields = ('reference_code', 'created_at')
    
    
@admin.register(TutorApplication)
class TutorApplicationAdmin(admin.ModelAdmin):
    list_display = (
        'application_code',
        'full_name',
        'highest_qualification',
        'years_experience',
        'subjects',
        'weekly_availability',
        'status',
        'created_at',
    )
    list_filter = ('status', 'years_experience', 'highest_qualification', 'weekly_availability', 'created_at')
    search_fields = ('full_name', 'email', 'phone', 'subjects', 'institution', 'teaching_bio')
    list_editable = ('status',)
    readonly_fields = ('application_code', 'created_at')