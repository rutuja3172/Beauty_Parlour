from django.contrib import admin
from .models import Appointment, User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("userName", "emailAddress", "mobileNumber", "subject")
    search_fields = ("userName", "emailAddress", "mobileNumber")


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "appointment_date", "phone", "created_at")
    list_filter = ("appointment_date", "created_at")
    search_fields = ("first_name", "last_name", "phone", "message")
