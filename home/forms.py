from django import forms
from .models import FreeLessonBooking
from .models import TutorApplication
import os

DAY_CHOICES = [
    ('Mon', 'Mon'),
    ('Tue', 'Tue'),
    ('Wed', 'Wed'),
    ('Thu', 'Thu'),
    ('Fri', 'Fri'),
    ('Sat', 'Sat'),
    ('Sun', 'Sun'),
]


class FreeLessonBookingForm(forms.ModelForm):
    preferred_days_list = forms.MultipleChoiceField(
        choices=DAY_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=True,
        error_messages={'required': 'Please pick at least one preferred day.'},
    )

    class Meta:
        model = FreeLessonBooking
        fields = [
            'booked_by',
            'student_name',
            'parent_name',
            'student_age',
            'grade_level',
            'subject',
            'curriculum',
            'tutor_preference',
            'learning_goals',
            'email',
            'phone',
            'country_timezone',
            'preferred_time',
            'preferred_contact',
        ]
        widgets = {
            'student_name': forms.TextInput(attrs={'placeholder': 'e.g. Zainab Tariq'}),
            'parent_name': forms.TextInput(attrs={'placeholder': 'e.g. Ayesha Tariq'}),
            'student_age': forms.NumberInput(attrs={'min': 4, 'max': 25, 'placeholder': 'e.g. 14'}),
            'grade_level': forms.TextInput(attrs={'placeholder': 'e.g. Grade 9 / O-2 / Year 10'}),
            'email': forms.EmailInput(attrs={'placeholder': 'you@example.com'}),
            'phone': forms.TextInput(attrs={'type': 'tel', 'placeholder': '+92 300 123 4567'}),
            'country_timezone': forms.TextInput(attrs={'placeholder': 'e.g. Pakistan (PKT)'}),
            'learning_goals': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Share any tricky chapters, upcoming exam dates, or what helps the student learn best...'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.preferred_days:
            self.fields['preferred_days_list'].initial = [
                d.strip() for d in self.instance.preferred_days.split(',') if d.strip()
            ]

    def clean_student_age(self):
        age = self.cleaned_data.get('student_age')
        if age is not None and (age < 4 or age > 25):
            raise forms.ValidationError('Please enter an age between 4 and 25.')
        return age

    def clean_phone(self):
        phone = (self.cleaned_data.get('phone') or '').strip()
        digits = [c for c in phone if c.isdigit()]
        if len(digits) < 7:
            raise forms.ValidationError('Please enter a valid WhatsApp or phone number.')
        return phone

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('booked_by') == 'parent' and not (cleaned.get('parent_name') or '').strip():
            self.add_error('parent_name', 'Please enter the parent or guardian name.')
        return cleaned

    def save(self, commit=True):
        instance = super().save(commit=False)
        days = self.cleaned_data.get('preferred_days_list', [])
        instance.preferred_days = ', '.join(days)
        if commit:
            instance.save()
        return instance
    
    
    
TUTOR_SUBJECT_CHOICES = [
    ('Maths', 'Maths'),
    ('Physics', 'Physics'),
    ('Chemistry', 'Chemistry'),
    ('Biology', 'Biology'),
    ('Science', 'General Science'),
    ('Coding', 'Coding & CS'),
    ('English', 'English'),
    ('Languages', 'Languages'),
    ('Quran & Tajweed', 'Quran & Tajweed'),
    ('Test Prep', 'SAT / IELTS / Test Prep'),
]

TUTOR_CURRICULUM_CHOICES = [
    ('O Levels / IGCSE', 'O Levels / IGCSE'),
    ('A Levels', 'A Levels'),
    ('IB (MYP / DP)', 'IB (MYP / DP)'),
    ('UK GCSE / KS3', 'UK GCSE / KS3'),
    ('US Common Core / AP', 'US Common Core / AP'),
    ('Matric / FSc', 'Matric / FSc'),
    ('Quran / Hifz / Ijazah', 'Quran / Hifz / Ijazah'),
]


class TutorApplicationForm(forms.ModelForm):
    subjects_list = forms.MultipleChoiceField(
        choices=TUTOR_SUBJECT_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=True,
        error_messages={'required': 'Please select at least one subject you can teach.'},
    )
    curricula_list = forms.MultipleChoiceField(
        choices=TUTOR_CURRICULUM_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=True,
        error_messages={'required': 'Please select at least one curriculum or level.'},
    )

    class Meta:
        model = TutorApplication
        fields = [
            'full_name',
            'email',
            'phone',
            'city_country',
            'languages_spoken',
            'highest_qualification',
            'institution',
            'years_experience',
            'weekly_availability',
            'expected_hourly_rate',
            'cv_file',
            'portfolio_or_video_url',
            'teaching_bio',
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'e.g. Ms. Amna Siddiqui'}),
            'email': forms.EmailInput(attrs={'placeholder': 'you@example.com'}),
            'phone': forms.TextInput(attrs={'type': 'tel', 'placeholder': '+92 300 123 4567'}),
            'city_country': forms.TextInput(attrs={'placeholder': 'e.g. Lahore, Pakistan'}),
            'languages_spoken': forms.TextInput(attrs={'placeholder': 'e.g. English, Urdu, Arabic'}),
            'institution': forms.TextInput(attrs={'placeholder': 'e.g. LUMS, NUST, University of London'}),
            'expected_hourly_rate': forms.TextInput(attrs={'placeholder': 'e.g. $12/hr or PKR 2,500/hr (optional)'}),
            'portfolio_or_video_url': forms.URLInput(attrs={'placeholder': 'https://linkedin.com/in/... or demo video link'}),
            'teaching_bio': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Tell us how you explain tricky concepts, your teaching style, and any notable student results...'
            }),
        }

    def clean_cv_file(self):
        cv = self.cleaned_data.get('cv_file')
        if not cv:
            raise forms.ValidationError('Please upload your CV or Resume (PDF, DOC, or DOCX).')
        ext = os.path.splitext(cv.name)[1].lower()
        if ext not in ('.pdf', '.doc', '.docx'):
            raise forms.ValidationError('Only PDF, DOC, or DOCX files are accepted.')
        if cv.size > 5 * 1024 * 1024:
            raise forms.ValidationError('CV file must be smaller than 5 MB.')
        return cv

    def clean_phone(self):
        phone = (self.cleaned_data.get('phone') or '').strip()
        if sum(c.isdigit() for c in phone) < 7:
            raise forms.ValidationError('Please enter a valid WhatsApp or phone number.')
        return phone

    def clean_teaching_bio(self):
        bio = (self.cleaned_data.get('teaching_bio') or '').strip()
        if len(bio) < 30:
            raise forms.ValidationError('Please write at least a couple of sentences (30+ characters) about your teaching style.')
        return bio

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.subjects = ', '.join(self.cleaned_data.get('subjects_list', []))
        instance.curricula = ', '.join(self.cleaned_data.get('curricula_list', []))
        if commit:
            instance.save()
        return instance