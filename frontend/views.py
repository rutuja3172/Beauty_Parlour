from datetime import datetime

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.shortcuts import redirect, render
from django.utils.dateparse import parse_date
from comman.models import (
    AboutPageForm,
    Appointment,
    HomepageForm,
    staticadd as StaticAdd,
    blog as BlogPost,
    contact as Contact,
    servicecpage as ServicePage,
    User as CustomerMessage,
)

# Create your views here.
def _contact_page_context(form_data=None, form_errors=None):
    return {
        "contact_infos": Contact.objects.order_by("id")[:3],
        "contact_info": Contact.objects.order_by("id").first(),
        "form_data": form_data or {},
        "form_errors": form_errors or [],
    }


def index(request, appointment_data=None, appointment_errors=None):
    context = {
        "homepage_forms": HomepageForm.objects.order_by("id")[:3],
        "blog_posts": BlogPost.objects.all().order_by("-id")[:3],
        "site_stats_records": StaticAdd.objects.order_by("id")[:3],
        "site_stats": StaticAdd.objects.order_by("id").first(),
        "contact_info": Contact.objects.order_by("-id").first(),
        "appointment_data": appointment_data or {},
        "appointment_errors": appointment_errors or [],
    }
    return render(request, "frontend/index.html", context)


def submit_appointment(request):
    if request.method != "POST":
        return redirect("frontend:index")

    appointment_data = {
        "first_name": request.POST.get("first_name", "").strip(),
        "last_name": request.POST.get("last_name", "").strip(),
        "appointment_date": request.POST.get("appointment_date", "").strip(),
        "phone": request.POST.get("phone", "").strip(),
        "message": request.POST.get("message", "").strip(),
    }
    errors = [
        f"{label} is required."
        for field, label in (
            ("first_name", "First name"),
            ("last_name", "Last name"),
            ("appointment_date", "Appointment date"),
            ("phone", "Phone"),
            ("message", "Message"),
        )
        if not appointment_data[field]
    ]

    appointment_date = parse_date(appointment_data["appointment_date"])
    if appointment_date is None and appointment_data["appointment_date"]:
        try:
            appointment_date = datetime.strptime(
                appointment_data["appointment_date"], "%m/%d/%Y"
            ).date()
        except ValueError:
            pass
    if appointment_data["appointment_date"] and appointment_date is None:
        errors.append("Enter a valid appointment date.")

    if errors:
        return index(request, appointment_data, errors)

    Appointment.objects.create(
        first_name=appointment_data["first_name"],
        last_name=appointment_data["last_name"],
        appointment_date=appointment_date,
        phone=appointment_data["phone"],
        message=appointment_data["message"],
    )
    messages.success(request, "Appointment request submitted successfully.")
    response = redirect("frontend:index")
    response["Location"] = f"{response['Location']}#appointment"
    return response


def user_appointments(request):
    if not request.session.get("admin_logged_in"):
        messages.error(request, "Please login first!")
        return redirect("login")
    appointments = Appointment.objects.all()
    return render(
        request,
        "frontend/UsarAppointment.html",
        {"appointments": appointments},
    )


def about(request):
    about_items = AboutPageForm.objects.all().order_by("id")
    return render(request, "frontend/about.html", {"about": about_items})


def services(request):
    service_items = ServicePage.objects.order_by("id")[:3]
    return render(request, "frontend/services.html", {"services": service_items})


def blog(request):
    blog_items = BlogPost.objects.all().order_by("-id")
    return render(request, "frontend/blog.html", {"blog": blog_items})


def blog_single(request):
    return render(request, 'frontend/blog-single.html')


def contact(request):
    return render(request, "frontend/contact.html", _contact_page_context())


def register(request):
    if request.method != "POST":
        return redirect("frontend:contact")

    form_data = {
        "name": request.POST.get("name", "").strip(),
        "email": request.POST.get("email", "").strip(),
        "mobile": request.POST.get("mobile", "").strip(),
        "subject": request.POST.get("subject", "").strip(),
        "address": request.POST.get("address", "").strip(),
    }
    required_fields = {
        "name": "Name",
        "email": "Email",
        "mobile": "Mobile number",
        "subject": "Subject",
        "address": "Address",
    }
    errors = [
        f"{label} is required."
        for field, label in required_fields.items()
        if not form_data[field]
    ]

    if form_data["email"]:
        try:
            validate_email(form_data["email"])
        except ValidationError:
            errors.append("Enter a valid email address.")

    for field, label in (
        ("name", "Name"),
        ("email", "Email"),
        ("mobile", "Mobile number"),
        ("subject", "Subject"),
        ("address", "Address"),
    ):
        if len(form_data[field]) > 175:
            errors.append(f"{label} must be 175 characters or fewer.")

    if errors:
        return render(
            request,
            "frontend/contact.html",
            _contact_page_context(form_data, errors),
        )

    CustomerMessage.objects.create(
        userName=form_data["name"],
        emailAddress=form_data["email"],
        mobileNumber=form_data["mobile"],
        homeAddress=form_data["address"],
        subject=form_data["subject"],
    )
    messages.success(request, "Your details were submitted successfully.")
    return redirect("frontend:contact")