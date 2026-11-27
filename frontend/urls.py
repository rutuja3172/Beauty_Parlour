from django.urls import path
from . import views

app_name = 'frontend'

urlpatterns = [
    path('', views.index, name='index'),
    path('index', views.index, name='index_page'),

    path('index.html', views.index, name='index_document'),

    path('about.html', views.about, name='about'),

    path('services.html', views.services, name='services'),

    path('blog.html', views.blog, name='blog'),

    path('blog-single.html', views.blog_single, name='blog_single'),
    
    path('contact.html', views.contact, name='contact'),
    path('contact-submit/', views.register, name='register'),
    path('appointment-submit/', views.submit_appointment, name='appointment_submit'),
]