from tempfile import TemporaryDirectory

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from comman.models import (
    Admin,
    AboutPageForm,
    Appointment,
    HomepageForm,
    blog as BlogModel,
    contact as ContactModel,
    servicecpage as ServicePageModel,
    staticadd as StaticAddModel,
    User as CustomerMessage,
    User as CustomerMessage,
)


class UserAppointmentsPageTests(TestCase):
    def test_admin_can_open_appointments_list(self):
        session = self.client.session
        session["admin_logged_in"] = True
        session["admin_id"] = 1
        session.save()

        Appointment.objects.create(
            first_name="Asha",
            last_name="Patil",
            appointment_date="2026-10-22",
            phone="1234567890",
            message="Hair appointment",
        )

        response = self.client.get("/parlour/userappointment/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Appointment requests")
        self.assertContains(response, "Asha")


class LogoutFlashMessageTests(TestCase):
    def test_logout_message_is_visible_on_login_page(self):
        session = self.client.session
        session["admin_logged_in"] = True
        session["admin_id"] = 1
        session.save()

        response = self.client.get("/parlour/logout/", follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Logged out successfully!")
        self.assertContains(response, "Swal.fire")
        self.assertContains(response, "toast: true")
        self.assertFalse(self.client.session.get("admin_logged_in", False))


class DashboardNavigationTests(TestCase):
    def test_dashboard_sidebar_link_navigates_from_service_list(self):
        response = self.client.get("/parlour/serviceceslist/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'href="/parlour/"')


class DashboardSummaryTests(TestCase):
    def test_dashboard_shows_registration_statuses_and_appointments_below(self):
        ServicePageModel.objects.create(
            First_Heading="Hair styling",
            description="Service description",
        )
        CustomerMessage.objects.create(
            userName="Customer",
            emailAddress="customer@example.com",
            mobileNumber="1234567890",
            subject="Inquiry",
            homeAddress="Customer address",
        )
        CustomerMessage.objects.create(
            userName="Rejected Customer",
            emailAddress="rejected@example.com",
            mobileNumber="1234567891",
            subject="Inquiry",
            homeAddress="Customer address",
            status=CustomerMessage.RegistrationStatus.REJECTED,
        )
        CustomerMessage.objects.create(
            userName="Approved Customer",
            emailAddress="approved@example.com",
            mobileNumber="1234567892",
            subject="Inquiry",
            homeAddress="Customer address",
            status=CustomerMessage.RegistrationStatus.APPROVED,
        )
        Appointment.objects.create(
            first_name="Asha",
            last_name="Patil",
            appointment_date="2026-10-22",
            phone="1234567890",
            message="Hair appointment",
        )

        response = self.client.get("/parlour/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["registration_count"], 3)
        self.assertEqual(response.context["rejected_count"], 1)
        self.assertEqual(response.context["approved_count"], 1)
        self.assertEqual(response.context["appointment_count"], 1)
        self.assertContains(response, "User Registrations")
        self.assertContains(response, "Registration List")
        self.assertContains(response, "Rejected Users")
        self.assertContains(response, "Approved Users")
        self.assertContains(response, "Appointment Requests")
        self.assertContains(response, "bg-danger")
        self.assertContains(response, "bg-success")
        self.assertContains(response, "bg-warning")
        self.assertContains(response, "bg-info")
        self.assertContains(response, 'class="small-box bg-info"')
        self.assertNotContains(response, "Recent appointment requests")
        self.assertNotContains(response, "Customer Inquiries")
        self.assertLess(
            response.content.index(b"Approved Users"),
            response.content.index(b"Appointment Requests"),
        )
        self.assertContains(response, 'href="/parlour/registrationlist/"')
        self.assertContains(response, 'href="/parlour/rejected/"')
        self.assertContains(response, 'href="/parlour/approved/"')
        self.assertContains(response, "href=\"/parlour/userappointment/\"")


class RegistrationListTests(TestCase):
    def setUp(self):
        self.registration = CustomerMessage.objects.create(
            userName="New customer",
            emailAddress="new@example.com",
            mobileNumber="1234567890",
            subject="Hair styling",
            homeAddress="Customer address",
        )
        session = self.client.session
        session["admin_logged_in"] = True
        session["admin_id"] = 1
        session.save()

    def test_registration_list_displays_pending_record_and_status_actions(self):
        response = self.client.get("/parlour/registrationlist/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "New customer")
        self.assertContains(response, "Pending")
        self.assertContains(
            response,
            f'action="/parlour/registrationstatus/{self.registration.pk}/"',
        )
        self.assertContains(response, 'value="approved"')
        self.assertContains(response, 'value="rejected"')
        self.assertContains(response, 'aria-label="Approve New customer"')
        self.assertContains(response, 'aria-label="Reject New customer"')
        self.assertContains(response, "d-inline-block")

    def test_approved_and_rejected_routes_render_separate_filtered_templates(self):
        approved = CustomerMessage.objects.create(
            userName="Approved customer",
            emailAddress="approved-list@example.com",
            mobileNumber="1234567891",
            subject="Approved inquiry",
            homeAddress="Approved address",
            status=CustomerMessage.RegistrationStatus.APPROVED,
        )
        rejected = CustomerMessage.objects.create(
            userName="Rejected customer",
            emailAddress="rejected-list@example.com",
            mobileNumber="1234567892",
            subject="Rejected inquiry",
            homeAddress="Rejected address",
            status=CustomerMessage.RegistrationStatus.REJECTED,
        )

        approved_response = self.client.get("/parlour/approved/")
        rejected_response = self.client.get("/parlour/rejected/")

        self.assertEqual(approved_response.status_code, 200)
        self.assertTemplateUsed(approved_response, "parlour/Approved.html")
        self.assertContains(approved_response, "Approved Users")
        self.assertContains(approved_response, approved.userName)
        self.assertContains(approved_response, "Action")
        self.assertContains(approved_response, 'value="rejected"')
        self.assertNotContains(approved_response, rejected.userName)
        self.assertNotContains(approved_response, self.registration.userName)

        self.assertEqual(rejected_response.status_code, 200)
        self.assertTemplateUsed(rejected_response, "parlour/Rejected.html")
        self.assertContains(rejected_response, "Rejected Users")
        self.assertContains(rejected_response, rejected.userName)
        self.assertContains(rejected_response, "Action")
        self.assertContains(rejected_response, 'value="approved"')
        self.assertNotContains(rejected_response, approved.userName)
        self.assertNotContains(rejected_response, self.registration.userName)

    def test_post_can_approve_registration(self):
        response = self.client.post(
            f"/parlour/registrationstatus/{self.registration.pk}/",
            {"status": CustomerMessage.RegistrationStatus.APPROVED},
        )

        self.assertRedirects(response, "/parlour/approved/")
        self.registration.refresh_from_db()
        self.assertEqual(
            self.registration.status,
            CustomerMessage.RegistrationStatus.APPROVED,
        )

    def test_post_can_reject_registration(self):
        response = self.client.post(
            f"/parlour/registrationstatus/{self.registration.pk}/",
            {"status": CustomerMessage.RegistrationStatus.REJECTED},
        )

        self.assertRedirects(response, "/parlour/rejected/")
        self.registration.refresh_from_db()
        self.assertEqual(
            self.registration.status,
            CustomerMessage.RegistrationStatus.REJECTED,
        )

    def test_get_does_not_change_registration_status(self):
        response = self.client.get(
            f"/parlour/registrationstatus/{self.registration.pk}/"
        )

        self.assertRedirects(response, "/parlour/registrationlist/")
        self.registration.refresh_from_db()
        self.assertEqual(
            self.registration.status,
            CustomerMessage.RegistrationStatus.PENDING,
        )


class HomepageDeleteTests(TestCase):
    def setUp(self):
        self.homepage = HomepageForm.objects.create(
            First_Heading="Delete me",
            description="Homepage content to delete",
        )
        session = self.client.session
        session["admin_logged_in"] = True
        session["admin_id"] = 1
        session.save()

    def test_homepage_list_uses_post_delete_form_with_csrf(self):
        response = self.client.get("/parlour/homepagelist/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f'action="/parlour/homepagedelete/{self.homepage.pk}/"',
        )
        self.assertContains(response, 'method="post"')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')

    def test_post_delete_removes_homepage_record(self):
        response = self.client.post(
            f"/parlour/homepagedelete/{self.homepage.pk}/"
        )

        self.assertRedirects(response, "/parlour/homepagelist/")
        self.assertFalse(
            HomepageForm.objects.filter(pk=self.homepage.pk).exists()
        )

    def test_get_delete_does_not_remove_homepage_record(self):
        response = self.client.get(
            f"/parlour/homepagedelete/{self.homepage.pk}/"
        )

        self.assertRedirects(response, "/parlour/homepagelist/")
        self.assertTrue(
            HomepageForm.objects.filter(pk=self.homepage.pk).exists()
        )


class AboutPageDeleteTests(TestCase):
    def setUp(self):
        self.about_page = AboutPageForm.objects.create(
            Heading="Delete this about record",
            description="About page description",
        )
        session = self.client.session
        session["admin_logged_in"] = True
        session["admin_id"] = 1
        session.save()

    def test_about_list_uses_post_delete_form_with_csrf_and_compact_table(self):
        response = self.client.get("/parlour/aboutpagelist/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f'action="/parlour/aboutpagedelete/{self.about_page.pk}/"',
        )
        self.assertContains(response, 'method="post"')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
        self.assertContains(response, "about-list-table")
        self.assertContains(response, "/static/parlour/js/custom.js")
        self.assertNotContains(response, "querySelectorAll('.flash-toast')")

    def test_post_delete_removes_about_record(self):
        response = self.client.post(
            f"/parlour/aboutpagedelete/{self.about_page.pk}/"
        )

        self.assertRedirects(response, "/parlour/aboutpagelist/")
        self.assertFalse(
            AboutPageForm.objects.filter(pk=self.about_page.pk).exists()
        )

    def test_get_delete_does_not_remove_about_record(self):
        response = self.client.get(
            f"/parlour/aboutpagedelete/{self.about_page.pk}/"
        )

        self.assertRedirects(response, "/parlour/aboutpagelist/")
        self.assertTrue(
            AboutPageForm.objects.filter(pk=self.about_page.pk).exists()
        )


class ProfileFormTests(TestCase):
    def setUp(self):
        self.admin = Admin.objects.create(
            emailAddress="admin@example.com",
            password="password",
            ParlourName="Original Parlour",
            adminName="Original Admin",
            mobileNumber="1234567890",
        )
        session = self.client.session
        session["admin_logged_in"] = True
        session["admin_id"] = self.admin.id
        session.save()

    def test_profile_page_renders_existing_admin_data(self):
        response = self.client.get("/parlour/profileform/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Original Parlour")
        self.assertContains(response, "Original Admin")
        self.assertContains(response, 'name="emailAddress"')

    def test_profile_update_saves_and_redirects_to_profile(self):
        response = self.client.post(
            "/parlour/profileform/",
            {
                "parlourName": "Updated Parlour",
                "adminName": "Updated Admin",
                "emailAddress": "updated@example.com",
                "mobileNumber": "9876543210",
            },
            follow=True,
        )

        self.assertRedirects(response, "/parlour/profileform/")
        self.admin.refresh_from_db()
        self.assertEqual(self.admin.ParlourName, "Updated Parlour")
        self.assertEqual(self.admin.adminName, "Updated Admin")
        self.assertEqual(self.admin.emailAddress, "updated@example.com")
        self.assertEqual(self.admin.mobileNumber, "9876543210")
        self.assertContains(response, "Updated Parlour")
        self.assertContains(response, "Updated Admin")


class PasswordPageTests(TestCase):
    def setUp(self):
        self.admin = Admin.objects.create(
            emailAddress="password-admin@example.com",
            password="old-password",
            ParlourName="Test Parlour",
            adminName="Test Admin",
            mobileNumber="1234567890",
        )
        session = self.client.session
        session["admin_logged_in"] = True
        session["admin_id"] = self.admin.id
        session.save()

    def test_password_page_get_renders_response(self):
        response = self.client.get("/parlour/passwordpage/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="currentPassword"')
        self.assertContains(response, 'name="newPassword"')
        self.assertContains(response, 'name="confirmPassword"')

    def test_password_page_updates_password(self):
        response = self.client.post(
            "/parlour/passwordpage/",
            {
                "currentPassword": "old-password",
                "newPassword": "new-password",
                "confirmPassword": "new-password",
            },
            follow=True,
        )

        self.assertRedirects(response, "/parlour/passwordpage/")
        self.admin.refresh_from_db()
        self.assertEqual(self.admin.password, "new-password")
        self.assertContains(response, "Password changed successfully!")


class LoginPageTests(TestCase):
    def test_login_page_renders_expected_form(self):
        response = self.client.get("/parlour/login/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="emailAddress"')
        self.assertContains(response, 'name="password"')
        self.assertContains(response, 'Sign In')


class ContactPageSubmissionTests(TestCase):
    def test_duplicate_contact_email_shows_message_without_creating_record(self):
        ContactModel.objects.create(
            Address="Existing address",
            mobileNumber="1234567890",
            emailAddress="rut@gmail.com",
            password="",
            Website="https://example.com",
        )

        response = self.client.post(
            "/parlour/contactpage/",
            {
                "Address": "sinnar",
                "mobileNumber": "1111111111",
                "emailAddress": "rut@gmail.com",
                "Website": "https://startbootstrap.com/themes",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A contact with this email address already exists.")
        self.assertContains(response, 'value="rut@gmail.com"')
        self.assertEqual(ContactModel.objects.count(), 1)


class AboutPageSubmissionTests(TestCase):
    def test_about_page_update_url_without_id_redirects_to_list(self):
        response = self.client.get("/parlour/aboutpageupdate/")

        self.assertRedirects(response, "/parlour/aboutpagelist/")

    def test_submit_about_page_saves_and_shows_record_in_list(self):
        with TemporaryDirectory() as media_root, self.settings(MEDIA_ROOT=media_root):
            response = self.client.post(
                "/parlour/aboutpage/",
                {
                    "aboutpageImage": SimpleUploadedFile(
                        "about.png",
                        b"\x89PNG\r\n\x1a\n",
                        content_type="image/png",
                    ),
                    "aboutpageHeading": "About our parlour",
                    "aboutpageDescription": "Beauty and care.",
                },
            )

            self.assertRedirects(response, "/parlour/aboutpagelist/")
            about_page = AboutPageForm.objects.get()
            self.assertEqual(about_page.Heading, "About our parlour")
            self.assertEqual(about_page.description, "Beauty and care.")
            self.assertTrue(about_page.Backgraund_image)

            response = self.client.get("/parlour/aboutpagelist/")
            self.assertContains(response, "About our parlour")
            self.assertContains(response, "Beauty and care.")

    def test_about_page_edit_link_opens_and_updates_selected_record(self):
        with TemporaryDirectory() as media_root, self.settings(MEDIA_ROOT=media_root):
            about_page = AboutPageForm.objects.create(
                Backgraund_image=SimpleUploadedFile(
                    "existing.png",
                    b"\x89PNG\r\n\x1a\n",
                    content_type="image/png",
                ),
                Heading="Original heading",
                description="Original description",
            )

            list_response = self.client.get("/parlour/aboutpagelist/")
            edit_url = f"/parlour/aboutpageupdate/{about_page.pk}/"
            self.assertContains(list_response, f'href="{edit_url}"')
            self.assertEqual(self.client.get(edit_url).status_code, 200)

            response = self.client.post(
                edit_url,
                {
                    "aboutpageHeading": "Updated heading",
                    "aboutpageDescription": "Updated description",
                },
            )

            self.assertRedirects(response, "/parlour/aboutpagelist/")
            about_page.refresh_from_db()
            self.assertEqual(about_page.Heading, "Updated heading")
            self.assertEqual(about_page.description, "Updated description")


class BlogUpdateTests(TestCase):
    def test_blog_update_form_shows_existing_values(self):
        blog = BlogModel.objects.create(
            First_Heading="Original heading",
            Second_Heading="Original subheading",
            description="Original description",
        )

        response = self.client.get(f"/parlour/blogupdate/{blog.pk}/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="blogHeading"')
        self.assertContains(response, 'value="Original heading"')
        self.assertContains(response, 'name="blogSecondHeading"')
        self.assertContains(response, 'value="Original subheading"')
        self.assertContains(response, "Original description")

    def test_blog_update_saves_fields_and_keeps_existing_image(self):
        with TemporaryDirectory() as media_root, self.settings(MEDIA_ROOT=media_root):
            blog = BlogModel.objects.create(
                First_Heading="Original heading",
                Backgraund_image=SimpleUploadedFile(
                    "existing.png",
                    b"\x89PNG\r\n\x1a\n",
                    content_type="image/png",
                ),
                Second_Heading="Original subheading",
                description="Original description",
            )
            original_image = blog.Backgraund_image.name

            response = self.client.post(
                f"/parlour/blogupdate/{blog.pk}/",
                {
                    "blogHeading": "Updated heading",
                    "blogSecondHeading": "Updated subheading",
                    "blogDescription": "Updated description",
                },
            )

            self.assertRedirects(response, "/parlour/bloglist/")
            blog.refresh_from_db()
            self.assertEqual(blog.First_Heading, "Updated heading")
            self.assertEqual(blog.Second_Heading, "Updated subheading")
            self.assertEqual(blog.description, "Updated description")
            self.assertEqual(blog.Backgraund_image.name, original_image)


class BlogDeleteTests(TestCase):
    def setUp(self):
        self.blog = BlogModel.objects.create(
            First_Heading="Delete this blog",
            Second_Heading="Blog subheading",
            description="Blog description",
        )
        session = self.client.session
        session["admin_logged_in"] = True
        session["admin_id"] = 1
        session.save()

    def test_blog_list_uses_post_delete_form_with_csrf(self):
        response = self.client.get("/parlour/bloglist/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f'action="/parlour/blogDelete/{self.blog.pk}/"',
        )
        self.assertContains(response, 'method="post"')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')

    def test_post_delete_removes_blog_record(self):
        response = self.client.post(f"/parlour/blogDelete/{self.blog.pk}/")

        self.assertRedirects(response, "/parlour/bloglist/")
        self.assertFalse(BlogModel.objects.filter(pk=self.blog.pk).exists())

    def test_get_delete_does_not_remove_blog_record(self):
        response = self.client.get(f"/parlour/blogDelete/{self.blog.pk}/")

        self.assertRedirects(response, "/parlour/bloglist/")
        self.assertTrue(BlogModel.objects.filter(pk=self.blog.pk).exists())


class StaticAddDeleteTests(TestCase):
    def setUp(self):
        self.static_info = StaticAddModel.objects.create(
            makeupOverDone=1,
            procedure=2,
            happyClient=3,
            skinTreatment=4,
        )
        session = self.client.session
        session["admin_logged_in"] = True
        session["admin_id"] = 1
        session.save()

    def test_static_list_uses_post_delete_form_with_csrf(self):
        response = self.client.get("/parlour/staticaddlist/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f'action="/parlour/staticaddDelete/{self.static_info.pk}/"',
        )
        self.assertContains(response, 'method="post"')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')

    def test_post_delete_removes_static_information(self):
        response = self.client.post(
            f"/parlour/staticaddDelete/{self.static_info.pk}/"
        )

        self.assertRedirects(response, "/parlour/staticaddlist/")
        self.assertFalse(
            StaticAddModel.objects.filter(pk=self.static_info.pk).exists()
        )

    def test_get_delete_does_not_remove_static_information(self):
        response = self.client.get(
            f"/parlour/staticaddDelete/{self.static_info.pk}/"
        )

        self.assertRedirects(response, "/parlour/staticaddlist/")
        self.assertTrue(
            StaticAddModel.objects.filter(pk=self.static_info.pk).exists()
        )


class ContactUpdateTests(TestCase):
    def test_contact_list_edit_link_opens_and_updates_selected_record(self):
        contact = ContactModel.objects.create(
            Address="Original address",
            mobileNumber="1234567890",
            emailAddress="original@example.com",
            password="unchanged",
            Website="https://example.com",
        )

        list_response = self.client.get("/parlour/contactlist/")
        edit_url = f"/parlour/contactpageupdate/{contact.pk}/"
        self.assertContains(list_response, f'href="{edit_url}"')
        self.assertEqual(self.client.get(edit_url).status_code, 200)

        response = self.client.post(
            edit_url,
            {
                "Address": "Updated address",
                "mobileNumber": "0987654321",
                "emailAddress": "updated@example.com",
                "Website": "https://updated.example.com",
            },
        )

        self.assertRedirects(response, "/parlour/contactlist/")
        contact.refresh_from_db()
        self.assertEqual(contact.Address, "Updated address")
        self.assertEqual(contact.mobileNumber, "0987654321")
        self.assertEqual(contact.emailAddress, "updated@example.com")
        self.assertEqual(contact.Website, "https://updated.example.com")
        self.assertEqual(contact.password, "unchanged")


class ServicePageUpdateTests(TestCase):
    def test_service_page_submission_saves_and_redirects_to_list(self):
        with TemporaryDirectory() as media_root, self.settings(MEDIA_ROOT=media_root):
            response = self.client.post(
                "/parlour/servicecpage/",
                {
                    "servicecpageImage": SimpleUploadedFile(
                        "service.png",
                        b"\x89PNG\r\n\x1a\n",
                        content_type="image/png",
                    ),
                    "servicecpageHeading": "Service heading",
                    "servicecpageSecondHeading": "Service subheading",
                    "servicecpageDescription": "Service description",
                },
            )

            self.assertRedirects(response, "/parlour/serviceceslist/")
            service = ServicePageModel.objects.get()
            self.assertEqual(service.First_Heading, "Service heading")
            self.assertEqual(service.Second_Heading, "Service subheading")
            self.assertEqual(service.description, "Service description")
            self.assertTrue(service.Backgraund_image)

    def test_service_list_edit_link_opens_and_updates_selected_record(self):
        with TemporaryDirectory() as media_root, self.settings(MEDIA_ROOT=media_root):
            service = ServicePageModel.objects.create(
                Backgraund_image=SimpleUploadedFile(
                    "service.png",
                    b"\x89PNG\r\n\x1a\n",
                    content_type="image/png",
                ),
                First_Heading="Original heading",
                Second_Heading="Original subheading",
                description="Original description",
            )

            list_response = self.client.get("/parlour/serviceceslist/")
            edit_url = f"/parlour/servicepageupdate/{service.pk}/"
            self.assertContains(list_response, f'href="{edit_url}"')
            self.assertEqual(self.client.get(edit_url).status_code, 200)

            response = self.client.post(
                edit_url,
                {
                    "servicecpageHeading": "Updated heading",
                    "servicecpageSecondHeading": "Updated subheading",
                    "servicecpageDescription": "Updated description",
                },
            )

            self.assertRedirects(response, "/parlour/serviceceslist/")
            service.refresh_from_db()
            self.assertEqual(service.First_Heading, "Updated heading")
            self.assertEqual(service.Second_Heading, "Updated subheading")
            self.assertEqual(service.description, "Updated description")


class ServicePageDeleteTests(TestCase):
    def setUp(self):
        self.service = ServicePageModel.objects.create(
            First_Heading="Delete this service",
            description="Service description",
        )
        session = self.client.session
        session["admin_logged_in"] = True
        session["admin_id"] = 1
        session.save()

    def test_service_list_uses_post_delete_form_with_csrf(self):
        response = self.client.get("/parlour/serviceceslist/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f'action="/parlour/servicepagedelete/{self.service.pk}/"',
        )
        self.assertContains(response, 'method="post"')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')

    def test_post_delete_removes_service_record(self):
        response = self.client.post(
            f"/parlour/servicepagedelete/{self.service.pk}/"
        )

        self.assertRedirects(response, "/parlour/serviceceslist/")
        self.assertFalse(
            ServicePageModel.objects.filter(pk=self.service.pk).exists()
        )

    def test_get_delete_does_not_remove_service_record(self):
        response = self.client.get(
            f"/parlour/servicepagedelete/{self.service.pk}/"
        )

        self.assertRedirects(response, "/parlour/serviceceslist/")
        self.assertTrue(
            ServicePageModel.objects.filter(pk=self.service.pk).exists()
        )


class ContactPageDeleteTests(TestCase):
    def setUp(self):
        self.contact = ContactModel.objects.create(
            Address="Delete this contact",
            mobileNumber="1234567890",
            emailAddress="delete@example.com",
            password="test-password",
            Website="https://example.com",
        )
        session = self.client.session
        session["admin_logged_in"] = True
        session["admin_id"] = 1
        session.save()

    def test_contact_list_uses_post_delete_form_with_csrf(self):
        response = self.client.get("/parlour/contactlist/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f'action="/parlour/contactdelete/{self.contact.pk}/"',
        )
        self.assertContains(response, 'method="post"')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')

    def test_post_delete_removes_contact_record(self):
        response = self.client.post(
            f"/parlour/contactdelete/{self.contact.pk}/"
        )

        self.assertRedirects(response, "/parlour/contactlist/")
        self.assertFalse(
            ContactModel.objects.filter(pk=self.contact.pk).exists()
        )

    def test_get_delete_does_not_remove_contact_record(self):
        response = self.client.get(
            f"/parlour/contactdelete/{self.contact.pk}/"
        )

        self.assertRedirects(response, "/parlour/contactlist/")
        self.assertTrue(
            ContactModel.objects.filter(pk=self.contact.pk).exists()
        )
