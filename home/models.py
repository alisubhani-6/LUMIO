from django.db import models


class FreeLessonBooking(models.Model):
    BOOKER_ROLE_CHOICES = [
        ('parent', 'Parent / Guardian'),
        ('student', 'Student'),
    ]

    SUBJECT_CHOICES = [
        ('Maths', 'Maths'),
        ('Science', 'Science'),
        ('Physics', 'Physics'),
        ('Chemistry', 'Chemistry'),
        ('Biology', 'Biology'),
        ('Coding', 'Coding & Tech'),
        ('English', 'English'),
        ('Languages', 'Languages'),
        ('Quran', 'Quran & Tajweed'),
        ('Test Prep', 'Exam / Test Prep'),
    ]

    CURRICULUM_CHOICES = [
        ('O Levels / IGCSE', 'O Levels / IGCSE'),
        ('A Levels', 'A Levels'),
        ('IB', 'IB (MYP / DP)'),
        ('UK GCSE / National', 'UK GCSE / National Curriculum'),
        ('US Common Core / AP', 'US Common Core / AP'),
        ('Matric / FSc', 'Matric / FSc'),
        ('Quran & Islamic Studies', 'Quran & Islamic Studies'),
        ('General / Other', 'General / Other'),
    ]

    TUTOR_PREF_CHOICES = [
        ('any', 'No preference'),
        ('female', 'Female tutor'),
        ('male', 'Male tutor'),
    ]

    TIME_SLOT_CHOICES = [
        ('Morning (8 AM – 12 PM)', 'Morning (8 AM – 12 PM)'),
        ('Afternoon (12 PM – 4 PM)', 'Afternoon (12 PM – 4 PM)'),
        ('Evening (4 PM – 8 PM)', 'Evening (4 PM – 8 PM)'),
        ('Late Evening (8 PM – 11 PM)', 'Late Evening (8 PM – 11 PM)'),
        ('Flexible', 'Flexible / Any time'),
    ]

    CONTACT_METHOD_CHOICES = [
        ('WhatsApp', 'WhatsApp'),
        ('Email', 'Email'),
        ('Phone Call', 'Phone Call'),
    ]

    STATUS_CHOICES = [
        ('new', 'New'),
        ('contacted', 'Contacted'),
        ('matched', 'Tutor Matched'),
        ('completed', 'Trial Completed'),
        ('cancelled', 'Cancelled'),
    ]

    # 1. Who is learning
    booked_by = models.CharField(max_length=12, choices=BOOKER_ROLE_CHOICES, default='parent')
    student_name = models.CharField(max_length=120)
    parent_name = models.CharField(max_length=120, blank=True, help_text="Required if booked by a parent/guardian.")
    student_age = models.PositiveSmallIntegerField()
    grade_level = models.CharField(max_length=60, help_text="e.g. Grade 9, Year 10, O-2")

    # 2. Subject & academic goals
    subject = models.CharField(max_length=40, choices=SUBJECT_CHOICES)
    curriculum = models.CharField(max_length=60, choices=CURRICULUM_CHOICES, default='O Levels / IGCSE')
    tutor_preference = models.CharField(max_length=10, choices=TUTOR_PREF_CHOICES, default='any')
    learning_goals = models.TextField(blank=True, help_text="Topics to focus on, upcoming exams, or learning style.")

    # 3. Schedule & contact details
    email = models.EmailField()
    phone = models.CharField(max_length=30, help_text="WhatsApp or phone number with country code.")
    country_timezone = models.CharField(max_length=100, default='Asia/Karachi')
    preferred_days = models.CharField(max_length=120, help_text="Comma-separated days, e.g. Mon, Wed, Sat")
    preferred_time = models.CharField(max_length=40, choices=TIME_SLOT_CHOICES, default='Evening (4 PM – 8 PM)')
    preferred_contact = models.CharField(max_length=20, choices=CONTACT_METHOD_CHOICES, default='WhatsApp')

    # Admin tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Free Lesson Booking'
        verbose_name_plural = 'Free Lesson Bookings'

    @property
    def reference_code(self):
        return f"LUM-{self.pk:04d}" if self.pk else "LUM-NEW"

    def __str__(self):
        return f"{self.reference_code} · {self.student_name} ({self.subject})"
    
    
    
    
    
class TutorApplication(models.Model):
    QUALIFICATION_CHOICES = [
        ('Bachelors (In Progress)', 'Bachelor’s (In Progress)'),
        ('Bachelors Degree', 'Bachelor’s Degree'),
        ('Masters Degree', 'Master’s / MPhil Degree'),
        ('PhD / Doctorate', 'PhD / Doctorate'),
        ('Alim / Ijazah / Hafiz', 'Alim / Ijazah / Hafiz Certification'),
        ('Professional Diploma', 'Professional / Teaching Certification'),
    ]

    EXPERIENCE_CHOICES = [
        ('Under 1 year', 'Under 1 year'),
        ('1-2 years', '1 – 2 years'),
        ('3-5 years', '3 – 5 years'),
        ('5+ years', '5+ years'),
    ]

    AVAILABILITY_CHOICES = [
        ('5-10 hrs/week', '5 – 10 hours / week'),
        ('10-20 hrs/week', '10 – 20 hours / week'),
        ('20-30 hrs/week', '20 – 30 hours / week'),
        ('30+ hrs/week', '30+ hours / week (Full-time)'),
    ]

    STATUS_CHOICES = [
        ('new', 'New Application'),
        ('shortlisted', 'Shortlisted'),
        ('demo_scheduled', 'Demo Lesson Scheduled'),
        ('approved', 'Approved Tutor'),
        ('rejected', 'Not Selected'),
    ]

    # Personal & Contact Info
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30, help_text="WhatsApp or phone number with country code.")
    city_country = models.CharField(max_length=100, help_text="e.g. Lahore, Pakistan")
    languages_spoken = models.CharField(max_length=140, default='English, Urdu')

    # Credentials & Expertise
    highest_qualification = models.CharField(max_length=50, choices=QUALIFICATION_CHOICES)
    institution = models.CharField(max_length=160, help_text="University, college, or seminary name.")
    years_experience = models.CharField(max_length=20, choices=EXPERIENCE_CHOICES, default='1-2 years')
    subjects = models.CharField(max_length=250, help_text="Comma-separated subjects you can teach.")
    curricula = models.CharField(max_length=250, help_text="Comma-separated exam boards / levels.")

    # Availability & Rate
    weekly_availability = models.CharField(max_length=30, choices=AVAILABILITY_CHOICES, default='10-20 hrs/week')
    expected_hourly_rate = models.CharField(max_length=40, blank=True, help_text="Optional, e.g. $12/hr or PKR 2,500/hr")

    # CV, Links & Pitch
    cv_file = models.FileField(upload_to='tutor_cvs/%Y/%m/')
    portfolio_or_video_url = models.URLField(blank=True, help_text="Optional LinkedIn, YouTube demo, or Google Drive link.")
    teaching_bio = models.TextField(help_text="Short bio & teaching style shown to families if approved.")

    # Admin Tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Tutor Application'
        verbose_name_plural = 'Tutor Applications'

    @property
    def application_code(self):
        return f"TUT-{self.pk:04d}" if self.pk else "TUT-NEW"

    def __str__(self):
        return f"{self.application_code} · {self.full_name} ({self.subjects})"