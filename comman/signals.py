from django.db.models.signals import post_migrate
from django.dispatch import receiver


@receiver(post_migrate)
def create_default_data(sender, **kwargs):

    if sender.name != 'comman':
        return

    from comman.models import Admin

    if not Admin.objects.filter(emailAddress="rutuja@gmail.com").exists():

        Admin.objects.create(
            emailAddress="rutuja@gmail.com",
            password="rutuja@123",
            ParlourName="Name of Parlour",
            adminName="Name of Admin",
            mobileNumber="7385139744",
            image=""
        )

        print("=" * 80)
        print("Default Admin Created")
        print("Email    : rutuja@gmail.com")
        print("Password : rutuja@123")
        print("=" * 80)

    else:
        print("Default Admin already Exists")