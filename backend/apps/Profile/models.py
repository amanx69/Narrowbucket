# accounts/models.py

from django.db import models
import uuid as uid
from django.contrib.auth import get_user_model
User= get_user_model()

def avatar_upload_to(instance, filename):
    return f"profile/{instance.user.id}/{filename}"


class Profile(models.Model):
    uuid=models.UUIDField(primary_key=True,editable=False,unique=True,default=uid.uuid4)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    profile_pic = models.ImageField(upload_to=avatar_upload_to, blank=True, null=True)
    username= models.CharField(max_length=10,unique=True,blank=True)
    bio  = models.TextField(blank=True)
    phone = models.CharField(max_length=15, blank=True)
    location= models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.email} — Profile"

    @property
    def total_media(self):
        return self.user.Media.count()


