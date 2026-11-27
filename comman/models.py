from django.db import models

# Create your models here. admin table creat

class Admin (models.Model):
    """admin/Admin information"""
    emailAddress = models.EmailField(max_length=175, unique=True)
    password = models.CharField(max_length=175)
    ParlourName = models.CharField(max_length=175)
    adminName = models.CharField(max_length=175)
    mobileNumber = models.CharField(max_length=175)
    image = models.ImageField(max_length=175, blank=True, null=True)

    class Meta:
          db_table = 'admin' 

    def __str__(self):
        return f"{self.adminName} - {self.ParlourName}"

class User (models.Model):
    """user/user information"""
    class RegistrationStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    userName = models.CharField(max_length=175)
    emailAddress = models.EmailField(max_length=175)
    mobileNumber = models.CharField(max_length=175)
    subject = models.TextField(max_length=175)
    homeAddress = models.TextField(max_length=175)
    status = models.CharField(
        max_length=10,
        choices=RegistrationStatus.choices,
        default=RegistrationStatus.PENDING,
    )

    class Meta:
        db_table = 'User'

    def __str__(self):
         return f"{self.userName} - {self.emailAddress} - {self.mobileNumber} - {self.subject} - {self.homeAddress} "


class Appointment(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    appointment_date = models.DateField()
    phone = models.CharField(max_length=20)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "appointment"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.appointment_date}"


class HomepageForm(models.Model):
        """Homepage form information"""
        Backgraund_image = models.ImageField(max_length=175, blank=True, null=True)
        First_Heading = models.CharField(max_length=175)
        Second_Backgraund_image = models.ImageField(max_length=175, blank=True, null=True)
        Second_Heading = models.CharField(max_length=175, null=True, blank=True)
        description = models.TextField()

        class Meta:
            db_table = 'homepageform'

        def __str__(self):
            return f"{self.First_Heading} - {self.description}"


class AboutPageForm(models.Model):
    """About page form information"""
    Backgraund_image = models.ImageField(max_length=175)
    Heading = models.CharField(max_length=175)
    description = models.TextField()

    class Meta:
        db_table = 'aboutpageform'

    def __str__(self):
        return f"{self.Heading} - {self.description}"


class staticadd(models.Model):
        """static page form information"""
        makeupOverDone = models.PositiveIntegerField(default=0)
        procedure = models.PositiveIntegerField(default=0)
        happyClient = models.PositiveIntegerField(default=0)
        skinTreatment = models.PositiveIntegerField(default=0)

        class Meta:
            db_table = 'staticadd'

        def __str__(self):
            return f"Static Info {self.id}"
        
class servicecpage(models.Model):
        """servicecpage form information"""
        Backgraund_image = models.ImageField(max_length=175, blank=True, null=True)
        First_Heading = models.CharField(max_length=175)
        Second_Backgraund_image = models.ImageField(max_length=175, blank=True, null=True)
        Second_Heading = models.CharField(max_length=175, null=True, blank=True)
        Third_Backgraund_image = models.ImageField(max_length=175, blank=True, null=True)
        Third_Heading = models.CharField(max_length=175, null=True, blank=True)
        Firstdescription = models.TextField(blank=True)
        Seconddescription = models.TextField(blank=True)
        Thirddescription = models.TextField(blank=True)
        description = models.TextField()

        class Meta:
            db_table = 'servicecpage'

        def __str__(self):
            return f"{self.First_Heading} - {self.description}"

class blog(models.Model):
        """blog form information"""
        First_Heading = models.CharField(max_length=175)
        Backgraund_image = models.ImageField(max_length=175, blank=True, null=True)
        Second_Heading = models.CharField(max_length=175, null=True, blank=True)
        description = models.TextField()

        class Meta:
            db_table = 'blog'

        def __str__(self):
            return f"{self.First_Heading} - {self.description}"


class contact (models.Model):
    """contact information"""
    Address = models.TextField(max_length=175)
    mobileNumber = models.CharField(max_length=175)
    emailAddress = models.EmailField(max_length=175, unique=True)
    password = models.CharField(max_length=175)
    Website = models.URLField(max_length=175)
    class Meta:
          db_table = 'contact' 

    def __str__(self):
        return self.Address