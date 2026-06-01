from django.db import models
from django.contrib.auth import get_user_model
import os
import uuid 
User= get_user_model()

def upload_to(instance, filename):

    folder = "photos"if instance.file_type==Media.PHOTO else "videos"
    return f"{folder}/{instance.user.email}/{filename}"

def compress_uplod_path(instance,filename):
    folder= "compress_photos"if instance.file_type==Media.PHOTO else "compress_video"
    return f"{folder}/{instance.user.email}/{filename}"

def thumbnail_upload_to(instance, filename):
    return f"thumbnails/{instance.user.email}/{filename}"

#! manager class
#TODO add multiple shortcut for filtring in future
class MediaManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted= False)
    
    
   
    

class Media(models.Model):
    
    PHOTO = "photo"
    VIDEO = "video"
    FILE_TYPE_CHOICES = [
        (PHOTO, "Photo"),
        (VIDEO, "Video"),
    ]
    uuid= models.UUIDField(default=uuid.uuid4,editable=False,unique=True,primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_media")
    file_type= models.CharField(max_length=10,choices=FILE_TYPE_CHOICES)
    mime_type = models.CharField(max_length=100, blank=True)
    file = models.FileField(upload_to=upload_to)
    compress_media= models.FileField(upload_to=compress_uplod_path,null=True,blank=True)
    thumbnail   = models.ImageField(
        upload_to=thumbnail_upload_to,
        blank=True,
        null=True
    )

    title= models.CharField(blank=True)
    is_deleted= models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    objects= MediaManager()
    all_object= models.Manager()
    
    
    
    class Meta:
        ordering = ["-uploaded_at"]
    

    def __str__(self):
        return f"[{self.file_type.upper()}] {self.title} — {self.user}"

  
    def save(self, *args, **kwargs):
     
        if self.mime_type and not self.file_type:
            self.file_type = (
                self.PHOTO if self.mime_type.startswith("image")
                else self.VIDEO
            )
       
        if not self.title and self.file:
            self.title = os.path.basename(self.file.name)

        super().save(*args, **kwargs)
        
        
    
    @property
    def is_photo(self):
        return self.file_type == self.PHOTO

    @property
    def is_video(self):
        return self.file_type == self.VIDEO
    
    
#! foled models
 
class Folder(models.Model):
    name= models.CharField(max_length=30,null=False,blank=False)
    created_at= models.DateTimeField(auto_now_add=True)
    updated_at= models.DateTimeField(null= True,blank= True)
    
    class Meta:
         ordering = ["-created_at"]
        