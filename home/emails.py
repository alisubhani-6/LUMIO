from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
import os


def send_booking_email(booking):
    if booking.booked_by == 'parent' and booking.parent_name:
        name = booking.parent_name
    else:
        name = booking.student_name

    html = render_to_string('advanced/emails/booking_confirmation.html', {
        'booking': booking,
        'greeting_name': name,
        'site_url': settings.SITE_URL,
    })

    text = (
        f"Hi {name},\n\n"
        f"We received the free lesson request for {booking.student_name}.\n"
        f"Reference: {booking.reference_code}\n\n"
        "We will match you with a tutor within 24 hours.\n\n"
        "Lumio Tutoring"
    )

    email = EmailMultiAlternatives(
        'Your free lesson request - ' + booking.reference_code,
        text,
        settings.DEFAULT_FROM_EMAIL,
        [booking.email],
    )
    email.attach_alternative(html, 'text/html')
    email.send()


def send_tutor_email(application):
    html = render_to_string('advanced/emails/tutor_application.html', {
        'application': application,
        'site_url': settings.SITE_URL,
    })

    text = (
        f"Hi {application.full_name},\n\n"
        "Thanks for applying to teach with Lumio.\n"
        f"Application code: {application.application_code}\n\n"
        "We will review it and email you soon.\n\n"
        "Lumio Tutoring"
    )

    email = EmailMultiAlternatives(
        'We received your tutor application - ' + application.application_code,
        text,
        settings.DEFAULT_FROM_EMAIL,
        [application.email],
    )
    email.attach_alternative(html, 'text/html')
    email.send()