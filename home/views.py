from email.mime import application

from django.shortcuts import render, redirect
from .forms import FreeLessonBookingForm, TutorApplicationForm
from .models import FreeLessonBooking, TutorApplication
import json
from django.conf import settings
from django.http import JsonResponse, request
from django.views.decorators.http import require_POST
from google import genai
from google.genai import types
from .emails import send_booking_email, send_tutor_email


def home(request):
    return render(request, 'advanced/home.html')


def quran(request):
    return render(request, 'advanced/quran.html')


def tutors(request):
    return render(request, 'advanced/tutors.html')


def why(request):
    return render(request, 'advanced/why.html')


def how(request):
    return render(request, 'advanced/how.html')


def contact(request):
    return render(request, 'advanced/contact.html')


def book_free_lesson(request):
    confirmed_booking = None
    booking_id = request.session.pop('confirmed_booking_id', None)
    if booking_id:
        confirmed_booking = FreeLessonBooking.objects.filter(pk=booking_id).first()

    if request.method == 'POST':
        form = FreeLessonBookingForm(request.POST)
        if form.is_valid():
            booking = form.save()
            try:
                send_booking_email(booking)
            except Exception as e:
                print('Booking email failed:', e)
            request.session['confirmed_booking_id'] = booking.pk
            return redirect('book_free_lesson')
    else:
        probe_form = FreeLessonBookingForm()
        initial = {}

        if request.GET.get('student_name'):
            initial['student_name'] = request.GET.get('student_name').strip()
        if request.GET.get('email'):
            initial['email'] = request.GET.get('email').strip()
        if request.GET.get('phone'):
            initial['phone'] = request.GET.get('phone').strip()
        if request.GET.get('subject'):
            subj = request.GET.get('subject').strip()
            if subj.lower() == 'test prep':
                subj = 'Test Prep'
            initial['subject'] = subj

        req_contact = request.GET.get('preferred_contact', '').strip().lower()
        if req_contact and 'preferred_contact' in probe_form.fields and hasattr(probe_form.fields['preferred_contact'], 'choices'):
            for val, label in probe_form.fields['preferred_contact'].choices:
                v_low = str(val).strip().lower()
                l_low = str(label).strip().lower()
                if req_contact in v_low or req_contact in l_low:
                    initial['preferred_contact'] = val
                    break

        req_day = request.GET.get('preferred_day', '').strip()
        if req_day and 'preferred_days_list' in probe_form.fields and hasattr(probe_form.fields['preferred_days_list'], 'choices'):
            d_low = req_day.lower()
            for val, label in probe_form.fields['preferred_days_list'].choices:
                v_low = str(val).strip().lower()
                l_low = str(label).strip().lower()
                if (
                    d_low in (v_low, l_low)
                    or (len(v_low) >= 3 and d_low.startswith(v_low))
                    or (len(l_low) >= 3 and d_low.startswith(l_low))
                ):
                    initial['preferred_days_list'] = [val]
                    break

        req_time = request.GET.get('preferred_time', '').strip()
        if req_time and 'preferred_time' in probe_form.fields:
            time_field = probe_form.fields['preferred_time']
            if hasattr(time_field, 'choices') and time_field.choices:
                t_low = req_time.lower()
                is_morning = 'am' in t_low or 'morning' in t_low
                is_evening = 'pm' in t_low or 'evening' in t_low
                is_afternoon = 'afternoon' in t_low
                for val, label in time_field.choices:
                    v_low = str(val).strip().lower()
                    l_low = str(label).strip().lower()
                    if not v_low:
                        continue
                    if t_low in (v_low, l_low):
                        initial['preferred_time'] = val
                        break
                    if is_morning and ('morning' in l_low or 'morning' in v_low):
                        initial['preferred_time'] = val
                        break
                    if is_evening and ('evening' in l_low or 'evening' in v_low):
                        initial['preferred_time'] = val
                        break
                    if is_afternoon and ('afternoon' in l_low or 'afternoon' in v_low):
                        initial['preferred_time'] = val
                        break
            else:
                initial['preferred_time'] = req_time

        day_note = request.GET.get('day_note', '').strip() or req_day
        if day_note or req_time:
            slot_parts = [p for p in (day_note, req_time) if p]
            initial['learning_goals'] = 'Preferred trial slot: ' + ' at '.join(slot_parts)

        form = FreeLessonBookingForm(initial=initial)

    return render(request, 'advanced/book_free_lesson.html', {
        'form': form,
        'confirmed_booking': confirmed_booking,
    })
    
    
def become_tutor(request):
    submitted_app = None
    app_id = request.session.pop('submitted_tutor_app_id', None)
    if app_id:
        submitted_app = TutorApplication.objects.filter(pk=app_id).first()

    if request.method == 'POST':
        form = TutorApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save()
            try:
                send_tutor_email(application)
            except Exception as e:
                print('Tutor email failed:', e)
            request.session['submitted_tutor_app_id'] = application.pk
            return redirect('become_tutor')
    else:
        form = TutorApplicationForm()

    return render(request, 'advanced/become_tutor.html', {
        'form': form,
        'submitted_app': submitted_app,
    })
    
    
LUMIO_SYSTEM_PROMPT = """
You are Lumio AI, the friendly, futuristic assistant for Lumio Tutoring.
Answer questions from students, parents, and prospective tutors clearly in 2-4 concise sentences.

Platform facts:
- Services: 1-to-1 online tutoring (Maths, Physics, Chemistry, Biology, Coding, English, Languages, SAT/IELTS) and Quran Academy (Qira'at, Tajweed, Hifz).
- Curricula: O Levels/IGCSE, A Levels, IB, UK GCSE/KS3, US Common Core/AP, Matric/FSc.
- Free Trial: New students/parents can book a free trial lesson at /book-free-lesson/ and get matched within 24 hours.
- Tutors: Educators can apply to teach (flexible hours, weekly payouts, global students) at /become-a-tutor/.
- Contact: hello@lumio.edu or the /contact/ page.

Rules:
- Keep answers warm, helpful, and brief.
- Never make up prices or policies not listed above; direct detailed pricing/custom requests to /book-free-lesson/ or hello@lumio.edu.
"""


def _fallback_reply(msg: str) -> str:
    m = msg.lower()
    if any(k in m for k in ('tutor', 'teach', 'job', 'apply', 'cv')):
        return "We'd love to have you teach with Lumio! You can set your own hours, get paid weekly, and apply in 3 minutes at /become-a-tutor/."
    if any(k in m for k in ('quran', 'tajweed', 'hifz', 'qiraat')):
        return "Our Quran Academy offers 1-to-1 Qira'at, Tajweed, and Hifz classes with certified teachers. Book a free trial at /book-free-lesson/."
    if any(k in m for k in ('free', 'book', 'trial', 'price', 'cost')):
        return "Every new student gets a free 1-to-1 trial lesson, matched with a vetted tutor within 24 hours. Book yours at /book-free-lesson/!"
    return "I can help with 1-to-1 tutoring, Quran Academy, booking a free trial (/book-free-lesson/), or joining as a tutor (/become-a-tutor/). What would you like to know?"


@require_POST
def chatbot_api(request):
    try:
        payload = json.loads(request.body.decode('utf-8'))
        user_message = (payload.get('message') or '').strip()
        history = payload.get('history', [])[-6:]  # keep last 6 turns for context
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({'reply': 'Invalid request.'}, status=400)

    if not user_message:
        return JsonResponse({'reply': 'Ask me anything about Lumio!'})

    api_key = getattr(settings, 'GEMINI_API_KEY', '')
    if not api_key:
        return JsonResponse({'reply': _fallback_reply(user_message)})

    try:
        client = genai.Client(api_key=api_key)
        contents = []
        for turn in history:
            role = 'user' if turn.get('role') == 'user' else 'model'
            text = (turn.get('text') or '').strip()
            if text:
                contents.append(types.Content(role=role, parts=[types.Part.from_text(text=text)]))
        contents.append(types.Content(role='user', parts=[types.Part.from_text(text=user_message)]))

        response = client.models.generate_content(
            model='gemini-3.5-flash-lite',
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=LUMIO_SYSTEM_PROMPT,
                max_output_tokens=220,
                temperature=0.6,
            ),
        )
        reply = (response.text or '').strip() or _fallback_reply(user_message)
        return JsonResponse({'reply': reply})
    except Exception:
        return JsonResponse({'reply': _fallback_reply(user_message)})