from django.urls import path, include
from . import views
from frontend.views import user_appointments

urlpatterns = [
    path('',views.dashboard, name='dashboard'),

    path('homepageform/', views.homepageform, name='homepageform'),
    path('homepagelist/', views.homepagelist, name='homepagelist'),
    path('homepageupdate/<int:id>/', views.homepageupdate, name='homepageupdate'),
    path('homepagedelete/<int:homepage_id>/', views.homepageDelete, name='homepagedelete'),

    path('aboutpage/', views.aboutpage, name='aboutpage'),
    path('aboutpagelist/', views.aboutpagelist, name='aboutpagelist'),
    path('aboutpageupdate/', views.aboutpageupdate_redirect, name='aboutpageupdate_redirect'),
    path('aboutpageupdate/<int:id>/', views.aboutpageupdate, name='aboutpageupdate'),
    path('aboutpagedelete/<int:aboutpage_id>/', views.aboutpageDelete, name='aboutpagedelete'),

    path('blog/', views.blog, name='blog'),
    path('bloglist/', views.bloglist, name='bloglist'),
    path('blogupdate/<int:id>/', views.blogupdate, name='blogupdate'),
    path('blogDelete/<int:blog_id>/', views.blogDelete, name='blogDelete'),

    path('contactpage/', views.contactpage, name='contactpage'),
    path('contactlist/', views.contactlist, name='contactlist'),
    path('contactpageupdate/<int:id>/', views.contactpageupdate, name='contactpageupdate'),
    path('contactdelete/<int:contact_id>/', views.contactDelete, name='contactdelete'),

    path('servicecpage/', views.servicecpage, name='servicecpage'),
    path('serviceceslist/', views.serviceceslist, name='serviceceslist'),
    path('servicepageupdate/<int:id>/', views.servicepageupdate, name='servicepageupdate'),
    path('servicepagedelete/<int:service_id>/', views.serviceDelete, name='servicepagedelete'),

    path('staticadd/', views.staticadd, name='staticadd'),
    path('staticaddlist/', views.staticaddlist, name='staticaddlist'),
    path('staticupdate/<int:id>/', views.staticupdate, name='staticupdate'),
    path('staticaddDelete/<int:staticadd_id>/', views.staticaddDelete, name='staticaddDelete'),

    path('profileform/', views.profileform, name='profileform'),
    path('registrationlist/', views.registrationlist, name='registrationlist'),
    path('approved/', views.approved_users, name='approved_users'),
    path('rejected/', views.rejected_users, name='rejected_users'),
    path('registrationstatus/<int:user_id>/', views.update_registration_status, name='registrationstatus'),
    path('userappointment/', user_appointments, name='userappointment'),
    path('passwordpage/', views.passwordpage, name='passwordpage'),
    path('logout/', views.logout, name='logout'),
    path('login/', views.login, name='login')
]