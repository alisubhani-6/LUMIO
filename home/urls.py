from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('quran/', views.quran, name='quran'),
    path('tutors/', views.tutors, name='tutors'),
    path('why/', views.why, name='why'),
    path('how/', views.how, name='how'),
    path('contact/', views.contact, name='contact'),
    path('book-free-lesson/', views.book_free_lesson, name='book_free_lesson'),
    path('become-a-tutor/', views.become_tutor, name='become_tutor'),
    path('api/chatbot/', views.chatbot_api, name='chatbot_api'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)