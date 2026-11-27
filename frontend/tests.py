import tempfile

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from comman.models import (
    AboutPageForm,
    Appointment,
    HomepageForm,
    User,
    contact,
    servicecpage,
    staticadd,
)


class HomepageRecordLimitTests(TestCase):
    def setUp(self):
        for number in range(1, 4):
            HomepageForm.objects.create(
                Backgraund_image=f"homepage/record-{number}.jpg",
                First_Heading=f"Homepage record {number}",
                description=f"Description for homepage {number}.",
            )

    def test_three_homepage_records_are_shown_together_without_a_carousel(self):
        response = self.client.get("/")
        html = response.content.decode()

        self.assertEqual(response.status_code, 200)
        self.assertIn('class="row"', html)
        self.assertNotIn("homepage-records-carousel", html)
        self.assertIn('class="flaticon-facial-treatment"', html)
        self.assertIn('class="flaticon-cosmetics"', html)
        self.assertIn('class="flaticon-curl"', html)
        self.assertLess(
            html.index("Homepage record 1"),
            html.index("Homepage record 2"),
        )
        self.assertLess(
            html.index("Homepage record 2"),
            html.index("Homepage record 3"),
        )

    def test_fourth_homepage_record_is_rejected(self):
        response = self.client.post(
            "/parlour/homepageform/",
            {
                "homepageHeading": "Homepage record 4",
                "homepageDescription": "Description for homepage 4.",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Only 3 homepage records can be added.")
        self.assertContains(response, "disabled")
        self.assertEqual(HomepageForm.objects.count(), 3)


class StaticRecordLimitTests(TestCase):
    def setUp(self):
        for number in range(1, 4):
            staticadd.objects.create(
                makeupOverDone=number * 10,
                procedure=number * 20,
                happyClient=number * 30,
                skinTreatment=number * 40,
            )

    def test_three_static_records_are_shown_in_order_in_a_looping_carousel(self):
        response = self.client.get("/")
        html = response.content.decode()

        self.assertEqual(response.status_code, 200)
        self.assertIn('class="owl-carousel static-records-carousel"', html)
        for value in ("10", "20", "30", "40", "60", "90", "120"):
            self.assertIn(f'data-number="{value}"', html)

    def test_fourth_static_record_is_rejected(self):
        response = self.client.post(
            "/parlour/staticadd/",
            {
                "makeupOverDone": "100",
                "procedure": "200",
                "happyClient": "300",
                "skinTreatment": "400",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Only 3 static records can be added.")
        self.assertContains(response, "disabled")
        self.assertEqual(staticadd.objects.count(), 3)


class ContactRecordLimitTests(TestCase):
    def setUp(self):
        for number in range(1, 4):
            contact.objects.create(
                Address=f"{number} Main Street",
                mobileNumber=f"123456789{number}",
                emailAddress=f"contact{number}@example.com",
                password="unused",
                Website=f"https://example{number}.com",
            )

    def test_three_contact_records_are_shown_in_order_in_a_looping_carousel(self):
        response = self.client.get("/contact.html")
        html = response.content.decode()

        self.assertEqual(response.status_code, 200)
        self.assertIn('class="owl-carousel contact-records-carousel"', html)
        self.assertLess(html.index("1 Main Street"), html.index("2 Main Street"))
        self.assertLess(html.index("2 Main Street"), html.index("3 Main Street"))
        self.assertIn("contact3@example.com", html)

    def test_fourth_contact_record_is_rejected(self):
        response = self.client.post(
            "/parlour/contactpage/",
            {
                "Address": "4 Main Street",
                "mobileNumber": "1234567894",
                "emailAddress": "contact4@example.com",
                "Website": "https://example4.com",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Only 3 contact records can be added.")
        self.assertContains(response, "disabled")
        self.assertEqual(contact.objects.count(), 3)


class ServiceThirdSlotTests(TestCase):
    def test_add_service_saves_third_image_and_heading(self):
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    "/parlour/servicecpage/",
                    {
                        "servicecpageHeading": "First service",
                        "servicecpageSecondHeading": "Second service",
                        "servicecpageThirdHeading": "Third service",
                        "servicecpageDescription": "Service details",
                        "servicecpageSecondDescription": "Second service details",
                        "servicecpageThirdDescription": "Third service details",
                        "servicecpageImage": SimpleUploadedFile(
                            "first.jpg", b"first image", content_type="image/jpeg"
                        ),
                        "servicecpageThirdImage": SimpleUploadedFile(
                            "third.jpg", b"third image", content_type="image/jpeg"
                        ),
                    },
                )

        self.assertRedirects(response, "/parlour/serviceceslist/")
        service = servicecpage.objects.get()
        self.assertEqual(service.Third_Heading, "Third service")
        self.assertEqual(service.Third_Backgraund_image.name, "third.jpg")
        self.assertEqual(service.Firstdescription, "Service details")
        self.assertEqual(service.Seconddescription, "Second service details")
        self.assertEqual(service.Thirddescription, "Third service details")

    def test_services_page_shows_third_image_and_heading(self):
        servicecpage.objects.create(
            Backgraund_image="first.jpg",
            First_Heading="First service",
            Second_Heading="Second service",
            Third_Backgraund_image="third.jpg",
            Third_Heading="Third service",
            description="Service details",
            Firstdescription="First service details",
            Seconddescription="Second service details",
            Thirddescription="Third service details",
        )

        response = self.client.get("/services.html")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Third service")
        self.assertContains(response, "/media/third.jpg")
        self.assertContains(response, 'class="media d-block text-center block-6 services"')
        self.assertContains(response, 'class="flaticon-curl"')
        self.assertContains(response, "First service details")
        self.assertContains(response, "Second service details")
        self.assertContains(response, "Third service details")

    def test_admin_service_list_shows_each_service_description(self):
        servicecpage.objects.create(
            Backgraund_image="first.jpg",
            First_Heading="First service",
            Second_Heading="Second service",
            Third_Heading="Third service",
            description="First service description",
            Firstdescription="First service description",
            Seconddescription="Second service description",
            Thirddescription="Third service description",
        )

        response = self.client.get("/parlour/serviceceslist/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "First service description")
        self.assertContains(response, "Second service description")
        self.assertContains(response, "Third service description")

    def test_update_service_saves_third_image_and_heading(self):
        service = servicecpage.objects.create(
            Backgraund_image="first.jpg",
            First_Heading="First service",
            description="Service details",
        )

        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    f"/parlour/servicepageupdate/{service.pk}/",
                    {
                        "servicecpageHeading": "First service",
                        "servicecpageThirdHeading": "Updated third service",
                        "servicecpageDescription": "Service details",
                        "servicecpageSecondDescription": "Updated second details",
                        "servicecpageThirdDescription": "Updated third details",
                        "servicecpageThirdImage": SimpleUploadedFile(
                            "updated-third.jpg",
                            b"third image",
                            content_type="image/jpeg",
                        ),
                    },
                )

        self.assertRedirects(response, "/parlour/serviceceslist/")
        service.refresh_from_db()
        self.assertEqual(service.Third_Heading, "Updated third service")
        self.assertEqual(service.Third_Backgraund_image.name, "updated-third.jpg")
        self.assertEqual(service.Seconddescription, "Updated second details")
        self.assertEqual(service.Thirddescription, "Updated third details")


class ServicePageRecordLimitTests(TestCase):
    def setUp(self):
        for number in range(1, 4):
            servicecpage.objects.create(
                Backgraund_image=f"services/record-{number}.jpg",
                First_Heading=f"Service record {number}",
                description=f"Description for service {number}.",
            )

    def test_three_service_records_are_shown_in_order_in_a_looping_carousel(self):
        response = self.client.get("/services.html")
        html = response.content.decode()

        self.assertEqual(response.status_code, 200)
        self.assertIn('class="owl-carousel service-records-carousel"', html)
        self.assertLess(
            html.index("Service record 1"),
            html.index("Service record 2"),
        )
        self.assertLess(
            html.index("Service record 2"),
            html.index("Service record 3"),
        )

    def test_fourth_service_record_is_rejected(self):
        response = self.client.post(
            "/parlour/servicecpage/",
            {
                "servicecpageHeading": "Service record 4",
                "servicecpageDescription": "Description for service 4.",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Only 3 service records can be added.")
        self.assertContains(response, "disabled")
        self.assertEqual(servicecpage.objects.count(), 3)


class AboutPageTests(TestCase):
    def setUp(self):
        for number in range(1, 4):
            AboutPageForm.objects.create(
                Backgraund_image=f"about/record-{number}.jpg",
                Heading=f"About record {number}",
                description=f"Description for record {number}.",
            )

    def test_about_records_are_shown_in_order_in_a_looping_carousel(self):
        response = self.client.get("/about.html")
        html = response.content.decode()

        self.assertEqual(response.status_code, 200)
        self.assertIn('class="owl-carousel about-carousel"', html)
        self.assertLess(
            html.index("About record 1"),
            html.index("About record 2"),
        )
        self.assertLess(
            html.index("About record 2"),
            html.index("About record 3"),
        )

    def test_fourth_about_record_is_rejected(self):
        response = self.client.post(
            "/parlour/aboutpage/",
            {
                "aboutpageHeading": "About record 4",
                "aboutpageDescription": "Description for record 4.",
                "aboutpageImage": SimpleUploadedFile(
                    "record-4.jpg",
                    b"image data",
                    content_type="image/jpeg",
                ),
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Only 3 About page records can be added.")
        self.assertContains(response, "disabled")
        self.assertEqual(AboutPageForm.objects.count(), 3)


class ContactFormTests(TestCase):
    def test_contact_form_uses_post_endpoint_and_csrf(self):
        response = self.client.get("/contact.html")
        html = response.content.decode()

        self.assertEqual(response.status_code, 200)
        self.assertIn('action="/contact-submit/"', html)
        self.assertIn('method="post"', html)
        self.assertIn('name="csrfmiddlewaretoken"', html)

    def test_contact_form_posts_and_saves_message(self):
        response = self.client.post(
            "/contact-submit/",
            {
                "name": "Rutuja",
                "email": "rutuja@example.com",
                "mobile": "7385139744",
                "subject": "Appointment request",
                "address": "Sinnar",
            },
        )

        self.assertRedirects(response, "/contact.html")
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(User.objects.get().userName, "Rutuja")

    def test_invalid_contact_submission_shows_errors_without_saving(self):
        response = self.client.post(
            "/contact-submit/",
            {
                "name": "",
                "email": "invalid-email",
                "mobile": "7385139744",
                "subject": "Appointment request",
                "address": "Sinnar",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Name is required.")
        self.assertContains(response, "Enter a valid email address.")
        self.assertEqual(User.objects.count(), 0)

    def test_submitted_messages_are_registered_in_django_admin(self):
        self.assertIn(User, admin.site._registry)

        User.objects.create(
            userName="Rutuja",
            emailAddress="rutuja@example.com",
            mobileNumber="7385139744",
            subject="Appointment request",
            homeAddress="Sinnar",
        )
        admin_user = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="test-password",
        )
        self.client.force_login(admin_user)

        response = self.client.get("/admin/comman/user/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Rutuja")


class AppointmentFormTests(TestCase):
    def test_homepage_renders_working_appointment_form(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'action="/appointment-submit/"')
        self.assertContains(response, 'method="post"')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
        self.assertContains(response, 'name="appointment_date"')
        self.assertContains(response, 'type="text"')

    def test_appointment_form_saves_to_database_and_redirects(self):
        response = self.client.post(
            "/appointment-submit/",
            {
                "first_name": "Rutuja",
                "last_name": "Mithe",
                "appointment_date": "2026-10-25",
                "phone": "7385139744",
                "message": "Hair appointment",
            },
        )

        self.assertRedirects(response, "/#appointment")
        appointment = Appointment.objects.get()
        self.assertEqual(appointment.first_name, "Rutuja")
        self.assertEqual(appointment.last_name, "Mithe")
        self.assertEqual(appointment.appointment_date.isoformat(), "2026-10-25")
        self.assertEqual(appointment.phone, "7385139744")
        self.assertEqual(appointment.message, "Hair appointment")

    def test_appointment_form_accepts_datepicker_date_format(self):
        response = self.client.post(
            "/appointment-submit/",
            {
                "first_name": "Rutuja",
                "last_name": "Mithe",
                "appointment_date": "10/30/2026",
                "phone": "7385139744",
                "message": "Hair appointment",
            },
        )

        self.assertRedirects(response, "/#appointment")
        appointment = Appointment.objects.get()
        self.assertEqual(appointment.appointment_date.isoformat(), "2026-10-30")

    def test_invalid_appointment_date_is_not_saved(self):
        response = self.client.post(
            "/appointment-submit/",
            {
                "first_name": "Rutuja",
                "last_name": "Mithe",
                "appointment_date": "not-a-date",
                "phone": "7385139744",
                "message": "Hair appointment",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Enter a valid appointment date.")
        self.assertEqual(Appointment.objects.count(), 0)

    def test_admin_appointment_page_lists_saved_requests(self):
        Appointment.objects.create(
            first_name="Rutuja",
            last_name="Mithe",
            appointment_date="2026-10-25",
            phone="7385139744",
            message="Hair appointment",
        )
        session = self.client.session
        session["admin_logged_in"] = True
        session["admin_id"] = 1
        session.save()

        response = self.client.get("/parlour/userappointment/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Rutuja")
        self.assertContains(response, "Hair appointment")
