import os
from django.core.files.storage import default_storage
from django.conf import settings
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.utils.text import get_valid_filename
from django.views.decorators.csrf import ensure_csrf_cookie
from comman.models import (
    AboutPageForm,
    Admin,
    Appointment,
    HomepageForm,
    User as CustomerMessage,
    staticadd as StaticAdd,
    blog as BlogModel,
    contact as ContactModel,
    servicecpage as ServicePageModel,
)

# Create your views here.
def dashboard(request):
    context = {
        "registration_count": CustomerMessage.objects.count(),
        "rejected_count": CustomerMessage.objects.filter(
            status=CustomerMessage.RegistrationStatus.REJECTED
        ).count(),
        "approved_count": CustomerMessage.objects.filter(
            status=CustomerMessage.RegistrationStatus.APPROVED
        ).count(),
        "appointment_count": Appointment.objects.count(),
    }
    return render(request, 'parlour/dashboard.html', context)


def registrationlist(request):
    if not request.session.get("admin_logged_in"):
        messages.error(request, "Please login first!")
        return redirect("login")

    return render(
        request,
        "parlour/registrationlist.html",
        {"registrations": CustomerMessage.objects.all()},
    )


def approved_users(request):
    if not request.session.get("admin_logged_in"):
        messages.error(request, "Please login first!")
        return redirect("login")

    registrations = CustomerMessage.objects.filter(
        status=CustomerMessage.RegistrationStatus.APPROVED
    )
    return render(request, "parlour/Approved.html", {"registrations": registrations})


def rejected_users(request):
    if not request.session.get("admin_logged_in"):
        messages.error(request, "Please login first!")
        return redirect("login")

    registrations = CustomerMessage.objects.filter(
        status=CustomerMessage.RegistrationStatus.REJECTED
    )
    return render(request, "parlour/Rejected.html", {"registrations": registrations})


def update_registration_status(request, user_id):
    if not request.session.get("admin_logged_in"):
        messages.error(request, "Please login first!")
        return redirect("login")
    if request.method != "POST":
        return redirect("registrationlist")

    status = request.POST.get("status")
    if status not in {
        CustomerMessage.RegistrationStatus.APPROVED,
        CustomerMessage.RegistrationStatus.REJECTED,
    }:
        messages.error(request, "Choose a valid registration status.")
        return redirect("registrationlist")

    registration = get_object_or_404(CustomerMessage, pk=user_id)
    registration.status = status
    registration.save(update_fields=["status"])
    messages.success(
        request,
        f"{registration.userName} registration marked as {registration.get_status_display()}.",
    )
    if status == CustomerMessage.RegistrationStatus.APPROVED:
        return redirect("approved_users")
    return redirect("rejected_users")

# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
HOMEPAGE_RECORD_LIMIT = 3


def homepagelist(request):
    homepage = HomepageForm.objects.order_by("id")
    return render(request, 'parlour/homapagelist.html', {'homepage': homepage})

# -----------------------------------------------------------------------------------
def homepageform(request):
    # if not request.session.get('parlour_logged_in'):
    #     messages.error(request, "Please login first!")
    #     return redirect('login')


    homepage_count = HomepageForm.objects.count()
    form_context = {
        "homepage_count": homepage_count,
        "homepage_limit": HOMEPAGE_RECORD_LIMIT,
    }

    if request.method == "POST":
        if homepage_count >= HOMEPAGE_RECORD_LIMIT:
            messages.error(
                request,
                f"Only {HOMEPAGE_RECORD_LIMIT} homepage records can be added. "
                "Delete an existing record before adding another.",
            )
            return render(request, "parlour/homepageform.html", form_context)

        Backgraund_image = request.FILES.get("homepageImage")
        First_heading = request.POST.get("homepageHeading", "").strip()
        Second_Backgraund_image = request.FILES.get("homepageSecondImage")
        Second_heading = request.POST.get("homepageSecondHeading", "").strip()
        description = request.POST.get("homepageDescription", "").strip()
        
        if not First_heading or not description or not Backgraund_image:
            messages.error(request, "Heading, description, and image are required.")
            return render(request, "parlour/homepageform.html", form_context)
        image_name = default_storage.save(
            get_valid_filename(Backgraund_image.name),
            Backgraund_image,
        )
        HomepageForm.objects.create(
            Backgraund_image=image_name,
            First_Heading=First_heading,
            Second_Backgraund_image=Second_Backgraund_image,
            Second_Heading=Second_heading,
            description=description,
        )
        messages.success(request, "Homepage added successfully!")
        return redirect("homepagelist")
    
    return render(request, 'parlour/homepageform.html', form_context)

# ------------------------------------------------------------------------------------------
def homepageupdate(request, id):
    homepage = get_object_or_404(HomepageForm, pk=id)

    if request.method == "POST":
        first_heading = request.POST.get("homepageHeading", "").strip()
        second_heading = request.POST.get("homepageSecondHeading", "").strip()
        background_image = request.FILES.get("homepageImage")
        second_background_image = request.FILES.get("homepageSecondImage")
        description = request.POST.get("homepageDescription", "").strip()

        if not first_heading or not description or not (background_image or homepage.Backgraund_image):
            messages.error(request, "Heading, description, and a background image are required.")
            return render(request, "parlour/homepageupdate.html", {"homepage": homepage})

        homepage.First_Heading = first_heading
        homepage.Second_Heading = second_heading
        homepage.description = description
        if background_image:
            homepage.Backgraund_image = background_image
        if second_background_image:
            homepage.Second_Backgraund_image = second_background_image
        homepage.save()

        messages.success(request, "Homepage updated successfully!")
        return redirect("homepagelist")

    return render(request, "parlour/homepageupdate.html", {"homepage": homepage})

# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def homepageDelete(request, homepage_id):
     if not request.session.get('admin_logged_in'):
        messages.error(request, "Please login first!")
        return redirect('login')
     if request.method != "POST":
          return redirect("homepagelist")

     homepage = get_object_or_404(HomepageForm, pk=homepage_id)
     homepage.delete()
     messages.success(request, "Homepage details deleted successfully!")
     return redirect("homepagelist")

# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
ABOUT_PAGE_RECORD_LIMIT = 3


def aboutpage(request):
    # if not request.session.get('parlour_logged_in'):
        #     messages.error(request, "Please login first!")
        #     return redirect('login')

    about_count = AboutPageForm.objects.count()
    form_context = {
        "about_count": about_count,
        "about_limit": ABOUT_PAGE_RECORD_LIMIT,
    }

    if request.method == "POST":
        if about_count >= ABOUT_PAGE_RECORD_LIMIT:
            messages.error(
                request,
                f"Only {ABOUT_PAGE_RECORD_LIMIT} About page records can be added. "
                "Delete an existing record before adding another.",
            )
            return render(request, "parlour/aboutpage.html", form_context)

        background_image = request.FILES.get("aboutpageImage")
        heading = request.POST.get("aboutpageHeading", "").strip()
        description = request.POST.get("aboutpageDescription", "").strip()

        if not heading or not description or not background_image:
            messages.error(request, "Heading, description, and image are required.")
            return render(request, "parlour/aboutpage.html", form_context)

        image_name = default_storage.save(
            get_valid_filename(background_image.name),
            background_image,
        )
        AboutPageForm.objects.create(
            Backgraund_image=image_name,
            Heading=heading,
            description=description,
        )
        messages.success(request, "About page added successfully!")
        return redirect("aboutpagelist")

    return render(request, 'parlour/aboutpage.html', form_context)

def aboutpagelist(request):
    aboutpage = AboutPageForm.objects.all()
    return render(request, 'parlour/aboutpagelist.html', {'aboutpage': aboutpage})

def aboutpageupdate_redirect(request):
        aboutpage = get_object_or_404(aboutpage, pk=id)
    
        if request.method == "POST":
            background_image = request.FILES.get("aboutpageImage")
            Heading = request.POST.get("aboutpageHeading", "").strip()
            description = request.POST.get("aboutpageDescription", "").strip()
    
            if not background_image or not Heading or not description:
                messages.error(request, "background_image, Heading, description")
                return render(request, "parlour/aboutpageupdate.html", {"aboutpage": aboutpage})
    
            aboutpage.background_image = background_image
            aboutpage.Heading = Heading
            aboutpage.description = description
            if background_image:
                aboutpage.Backgraund_image = background_image
    
            messages.success(request, "aboutpage updated successfully!")
            return redirect("aboutpagelist")

# -----------------------------------------------------------------------------------
def aboutpageupdate(request, id):
    aboutpage = get_object_or_404(AboutPageForm, pk=id)

    if request.method == "POST":
        background_image = request.FILES.get("aboutpageImage")
        heading = request.POST.get("aboutpageHeading", "").strip()
        description = request.POST.get("aboutpageDescription", "").strip()

        if not heading or not description:
            messages.error(request, "Heading and description are required.")
            return render(request, "parlour/aboutpageupdate.html", {"aboutpage": aboutpage})

        aboutpage.Heading = heading
        aboutpage.description = description
        if background_image:
            aboutpage.Backgraund_image = background_image
        aboutpage.save()

        messages.success(request, "About page updated successfully!")
        return redirect("aboutpagelist")

    return render(request, "parlour/aboutpageupdate.html", {"aboutpage": aboutpage})

# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def aboutpageDelete(request, aboutpage_id):
     if not request.session.get('admin_logged_in'):
        messages.error(request, "Please login first!")
        return redirect('login')
     if request.method != "POST":
          return redirect("aboutpagelist")

     aboutpage = get_object_or_404(AboutPageForm, pk=aboutpage_id)
     aboutpage.delete()
     messages.success(request, "About page details deleted successfully!")
     return redirect("aboutpagelist")

# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def blog(request):
    if request.method == "POST":
        first_heading = request.POST.get("first_Heading")
        image = request.FILES.get("image")
        second_heading = request.POST.get("second_Heading")
        description = request.POST.get("description")

        if not first_heading or not description or not image:
                    messages.error(request, "Heading, description, and image are required.")
                    return render(request, "parlour/blog.html")
        
        if first_heading and image and second_heading and description:
            BlogModel.objects.create(
                First_Heading=first_heading,
                Backgraund_image=image,
                Second_Heading=second_heading,
                description=description,
            )
            return redirect("bloglist")

    return render(request, "parlour/blog.html")


def bloglist(request):
    blog = BlogModel.objects.all()
    return render(request, 'parlour/bloglist.html', {'blogs': blog})

def blogupdate(request, id):
    blog_item = get_object_or_404(BlogModel, pk=id)

    if request.method == "POST":
        first_heading = request.POST.get("blogHeading", "").strip()
        second_heading = request.POST.get("blogSecondHeading", "").strip()
        background_image = request.FILES.get("blogImage")
        description = request.POST.get("blogDescription", "").strip()

        if not first_heading or not description or not (background_image or blog_item.Backgraund_image):
            messages.error(request, "Heading, description, and a background image are required.")
            return render(request, "parlour/blogupdate.html", {"blog": blog_item})

        blog_item.First_Heading = first_heading
        blog_item.Second_Heading = second_heading
        blog_item.description = description
        if background_image:
            blog_item.Backgraund_image = background_image
        blog_item.save()

        messages.success(request, "Blog updated successfully!")
        return redirect("bloglist")

    return render(request, 'parlour/blogupdate.html', {"blog": blog_item})

# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def blogDelete(request, blog_id):
     if not request.session.get('admin_logged_in'):
        messages.error(request, "Please login first!")
        return redirect('login')
     if request.method != "POST":
          return redirect("bloglist")

     blog = get_object_or_404(BlogModel, pk=blog_id)
     blog.delete()
     messages.success(request, "Blog details deleted successfully!")
     return redirect("bloglist")

# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
# @ensure_csrf_cookie
CONTACT_RECORD_LIMIT = 3


def contactpage(request):
    contact_count = ContactModel.objects.count()
    form_context = {
        "contact_count": contact_count,
        "contact_limit": CONTACT_RECORD_LIMIT,
    }

    if request.method == "POST":
        if contact_count >= CONTACT_RECORD_LIMIT:
            messages.error(
                request,
                f"Only {CONTACT_RECORD_LIMIT} contact records can be added. "
                "Delete an existing record before adding another.",
            )
            return render(request, "parlour/contactpage.html", form_context)

        address = request.POST.get("Address", "").strip()
        mobile_number = request.POST.get("mobileNumber", "").strip()
        email_address = request.POST.get("emailAddress", "").strip()
        website = request.POST.get("Website", "").strip()
        contact_data = {
            "Address": address,
            "mobileNumber": mobile_number,
            "emailAddress": email_address,
            "Website": website,
        }

        if not address or not website or not mobile_number or not email_address:
            messages.error(request, "Address, phone, email, and website are required.")
            return render(
                request,
                "parlour/contactpage.html",
                {**form_context, "contact_data": contact_data},
            )

        if ContactModel.objects.filter(emailAddress=email_address).exists():
            messages.error(
                request,
                "A contact with this email address already exists. Use a different email or update the existing contact.",
            )
            return render(
                request,
                "parlour/contactpage.html",
                {**form_context, "contact_data": contact_data},
            )

        ContactModel.objects.create(
            Address=address,
            mobileNumber=mobile_number,
            emailAddress=email_address,
            Website=website,
        )
        messages.success(request, "Contact information added successfully.")
        return redirect("contactlist")
    
    return render(request, "parlour/contactpage.html", form_context)

def contactlist(request):
    contacts = ContactModel.objects.order_by("id")
    return render(request, 'parlour/contactlist.html', {'contacts': contacts})

def contactpageupdate(request, id):
    contact_item = get_object_or_404(ContactModel, pk=id)

    if request.method == "POST":
        address = request.POST.get("Address", "").strip()
        mobile_number = request.POST.get("mobileNumber", "").strip()
        email_address = request.POST.get("emailAddress", "").strip()
        website = request.POST.get("Website", "").strip()

        if not address or not mobile_number or not email_address or not website:
            messages.error(request, "Address, phone, email, and website are required.")
            return render(request, "parlour/contactpageupdate.html", {"contact": contact_item})

        if ContactModel.objects.exclude(pk=contact_item.pk).filter(emailAddress=email_address).exists():
            messages.error(request, "A contact with this email address already exists.")
            return render(request, "parlour/contactpageupdate.html", {"contact": contact_item})

        contact_item.Address = address
        contact_item.mobileNumber = mobile_number
        contact_item.emailAddress = email_address
        contact_item.Website = website
        contact_item.save()

        messages.success(request, "Contact information updated successfully.")
        return redirect("contactlist")

    return render(request, "parlour/contactpageupdate.html", {"contact": contact_item})

# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def contactDelete(request, contact_id):
     if not request.session.get('admin_logged_in'):
        messages.error(request, "Please login first!")
        return redirect('login')
     if request.method != "POST":
          return redirect("contactlist")

     contact = get_object_or_404(ContactModel, pk=contact_id)
     contact.delete()
     messages.success(request, "Contact details deleted successfully!")
     return redirect("contactlist")

# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
SERVICE_PAGE_RECORD_LIMIT = 3


def servicecpage(request):
    service_count = ServicePageModel.objects.count()
    form_context = {
        "service_count": service_count,
        "service_limit": SERVICE_PAGE_RECORD_LIMIT,
    }

    if request.method == "POST":
            if service_count >= SERVICE_PAGE_RECORD_LIMIT:
                messages.error(
                    request,
                    f"Only {SERVICE_PAGE_RECORD_LIMIT} service records can be added. "
                    "Delete an existing record before adding another.",
                )
                return render(request, "parlour/servicecpage.html", form_context)

            background_image = request.FILES.get("servicecpageImage")
            first_heading = request.POST.get("servicecpageHeading", "").strip()
            second_background_image = request.FILES.get("servicecpageSecondImage")
            second_heading = request.POST.get("servicecpageSecondHeading", "").strip()
            third_background_image = request.FILES.get("servicecpageThirdImage") or request.FILES.get("servicecpagethridImage")
            third_heading = request.POST.get("servicecpageThirdHeading", "").strip()
            description = request.POST.get("servicecpageDescription", "").strip()
            second_description = request.POST.get("servicecpageSecondDescription", "").strip()
            third_description = request.POST.get("servicecpageThirdDescription", "").strip()
            
            if not first_heading or not description or not background_image:
                messages.error(request, "Heading, description, and image are required.")
                return render(request, "parlour/servicecpage.html", form_context)
            ServicePageModel.objects.create(
                Backgraund_image=background_image,
                First_Heading=first_heading,
                Second_Backgraund_image=second_background_image,
                Second_Heading=second_heading,
                Third_Backgraund_image=third_background_image,
                Third_Heading=third_heading,
                Firstdescription=description,
                Seconddescription=second_description,
                Thirddescription=third_description,
                description=description,
            )
            messages.success(request, "Service page added successfully!")
            return redirect("serviceceslist")
    
    return render(request, 'parlour/servicecpage.html', form_context)

def serviceceslist(request):
    services = ServicePageModel.objects.order_by("id")
    return render(request, 'parlour/serviceceslist.html', {'services': services})

def servicepageupdate(request, id):
    service = get_object_or_404(ServicePageModel, pk=id)

    if request.method == "POST":
        first_heading = request.POST.get("servicecpageHeading", "").strip()
        second_heading = request.POST.get("servicecpageSecondHeading", "").strip()
        third_heading = request.POST.get("servicecpageThirdHeading", "").strip()
        background_image = request.FILES.get("servicecpageImage")
        second_background_image = request.FILES.get("servicecpageSecondImage")
        third_background_image = request.FILES.get("servicecpageThirdImage")
        description = request.POST.get("servicecpageDescription", "").strip()
        second_description = request.POST.get("servicecpageSecondDescription", "").strip()
        third_description = request.POST.get("servicecpageThirdDescription", "").strip()

        if not first_heading or not description or not (background_image or service.Backgraund_image):
            messages.error(request, "Heading, description, and a background image are required.")
            return render(request, "parlour/servicepageupdate.html", {"service": service})

        service.First_Heading = first_heading
        service.Second_Heading = second_heading
        service.Third_Heading = third_heading
        service.Firstdescription = description
        service.Seconddescription = second_description
        service.Thirddescription = third_description
        service.description = description
        if background_image:
            service.Backgraund_image = background_image
        if second_background_image:
            service.Second_Backgraund_image = second_background_image
        if third_background_image:
            service.Third_Backgraund_image = third_background_image
        service.save()

        messages.success(request, "Service page updated successfully!")
        return redirect("serviceceslist")

    return render(request, "parlour/servicepageupdate.html", {"service": service})

# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def serviceDelete(request, service_id):
     if not request.session.get('admin_logged_in'):
        messages.error(request, "Please login first!")
        return redirect('login')
     if request.method != "POST":
          return redirect("serviceceslist")

     service = get_object_or_404(ServicePageModel, pk=service_id)
     service.delete()
     messages.success(request, "Service details deleted successfully!")
     return redirect("serviceceslist")

# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
STATIC_RECORD_LIMIT = 3


def staticadd(request):
    static_count = StaticAdd.objects.count()
    form_context = {
        "static_count": static_count,
        "static_limit": STATIC_RECORD_LIMIT,
    }

    if request.method == "POST":
        if static_count >= STATIC_RECORD_LIMIT:
            messages.error(
                request,
                f"Only {STATIC_RECORD_LIMIT} static records can be added. "
                "Delete an existing record before adding another.",
            )
            return render(request, "parlour/staticadd.html", form_context)

        StaticAdd.objects.create(
            makeupOverDone=request.POST.get("makeupOverDone") or 0,
            procedure=request.POST.get("procedure") or 0,
            happyClient=request.POST.get("happyClient") or 0,
            skinTreatment=request.POST.get("skinTreatment") or 0,
        )
        messages.success(request, "Static information added successfully!")
        return redirect("staticaddlist")

    return render(request, "parlour/staticadd.html", form_context)


def staticaddlist(request):
    static = StaticAdd.objects.order_by("id")
    return render(request, 'parlour/staticaddlist.html', {'staticadd': static})

def staticupdate(request, id):
        staticadd = get_object_or_404(StaticAdd, pk=id)
    
        if request.method == "POST":
            Makeup_Over_Done = request.POST.get("staticaddMakeup_Over_Done", "").strip()
            Procedure = request.POST.get("staticaddProcedure", "").strip()
            Happy_Client = request.FILES.get("staticaddHappy_Client")
            Skin_Treatment = request.FILES.get("staticaddSkin_Treatment")
            
    
            if not Makeup_Over_Done or not Procedure or not Happy_Client or not Skin_Treatment:
                messages.error(request, "Makeup over Done, Procedure, and a Happy Client are required.")
                return render(request, "parlour/staticupdate.html", {"staticadd": staticadd})
    
            staticadd.Makeup_Over_Done = Makeup_Over_Done
            staticadd.Procedure = Procedure
            staticadd.Happy_Client = Happy_Client
            staticadd.Skin_Treatment = Skin_Treatment
    
            messages.success(request, "staticadd updated successfully!")
            return redirect("staticaddlist")
        return render(request, 'parlour/staticupdate.html')

# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def staticaddDelete(request, staticadd_id):
     if not request.session.get('admin_logged_in'):
        messages.error(request, "Please login first!")
        return redirect('login')
     if request.method != "POST":
          return redirect("staticaddlist")

     staticadd = get_object_or_404(StaticAdd, pk=staticadd_id)
     staticadd.delete()
     messages.success(request, "Static add details deleted successfully!")
     return redirect("staticaddlist")

# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def profileform(request):
    """Show profile form."""
    if not request.session.get('admin_logged_in'):
        messages.error(request, "Please login first!")
        return redirect('login')

    admin = get_object_or_404(
        Admin,
        id=request.session.get('admin_id'),
    )

    if request.method == "POST":
        admin.ParlourName = request.POST.get("parlourName", "").strip()
        admin.adminName = request.POST.get("adminName", "").strip()
        admin.emailAddress = request.POST.get("emailAddress", "").strip()
        admin.mobileNumber = request.POST.get("mobileNumber", "").strip()
#_______________________________________________image uploade code____________
        uploaded_image = request.FILES.get("image")
        if uploaded_image:
            file_ext = os.path.splitext(uploaded_image.name)[1].lower()
            if file_ext in {'.heic', '.heif'}:
                messages.error(request, "HEIC/HEIF files are not supported in browser preview. Please upload JPG, PNG, or WEBP image.")
                return redirect('profileform')

            image_folder = os.path.join(settings.MEDIA_ROOT, "parlour")
            os.makedirs(image_folder, exist_ok=True)
            image_name = get_valid_filename(
                f"parlour_{admin.id}_{uploaded_image.name}"
            )
            image_path = os.path.join(image_folder, image_name)
            with open(image_path, "wb+") as destination:
                for chunk in uploaded_image.chunks():
                    destination.write(chunk)
            admin.image = f"parlour/{image_name}"
    #______________________________________________________________imagecode___________
        admin.save(update_fields=[
            "adminName",
            "ParlourName",
            "emailAddress",
            "mobileNumber",
            "image",
        ]) 

        request.session["admin_name"] = admin.adminName
        request.session["parlour_name"] = admin.ParlourName
        request.session["admin_mobile"] = admin.mobileNumber
        request.session["admin_image"] = admin.image.name if admin.image else ""
        messages.success(request, "Profile updated successfully!")
        return redirect("profileform")
   
    return render(request, "parlour/profile.html", {"admin": admin})

# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def passwordpage(request):
    if not request.session.get('admin_logged_in'):
        messages.error(request, "Please login first!")
        return redirect('login')

    admin = get_object_or_404(Admin, id=request.session.get('admin_id'))

    if request.method == "POST":
        current_password = request.POST.get("currentPassword", "").strip()
        new_password = request.POST.get("newPassword", "").strip()
        confirm_password = request.POST.get("confirmPassword", "").strip()

        if admin.password != current_password:
            messages.error(request, "Current password is incorrect!")
            return redirect('passwordpage')

        if not new_password:
            messages.error(request, "New password is required.")
            return redirect('passwordpage')

        if new_password != confirm_password:
            messages.error(request, "New password and confirm password do not match!")
            return redirect('passwordpage')

        admin.password = new_password
        admin.save(update_fields=["password"])
        messages.success(request, "Password changed successfully!")
        return redirect('passwordpage')

    return render(request, 'parlour/passwordpage.html')

# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def logout(request):

    # Remove specific session keys
    request.session.pop('admin_logged_in', None)
    request.session.pop('admin_id', None)
    request.session.pop('admin_name', None)
    request.session.pop('parlour_name', None)
    request.session.pop('admin_mobile', None)
    request.session.pop('admin_image', None)

    messages.success(request, "Logged out successfully!")

    return redirect('login')

# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
def login(request):
    if request.session.get('admin_logged_in'):
        return redirect('dashboard')

    if request.method == 'POST':
        email = request.POST.get('emailAddress')
        password = request.POST.get('password')

        try:
            admin_obj = Admin.objects.get(
                emailAddress=email,
                password=password
            )

            request.session['admin_logged_in'] = True
            request.session['admin_id'] = admin_obj.id
            request.session['admin_name'] = admin_obj.adminName
            request.session['parlour_name'] = admin_obj.ParlourName
            request.session['admin_mobile'] = admin_obj.mobileNumber
            request.session['admin_image'] = (
                admin_obj.image.name if admin_obj.image else ""
            )

            messages.success(
                request,
                "Login successful! Welcome to Wedding Parlour Dashboard!"
            )
            return redirect('dashboard')

        except Admin.DoesNotExist:
            messages.error(request, "Invalid email or password!")

    return render(request, 'parlour/login.html')
