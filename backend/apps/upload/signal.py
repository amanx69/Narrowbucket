
from django.db.models.signals import post_delete, pre_save
from django.dispatch import receiver
from .models import Media


# @receiver(post_delete,sender=Media)
# def delete_media_files(sender, instance, **kwargs):
    
#     if instance.file:
#         instance.file.delete(save=False)
#         print(f"deleted{instance.title}")
#     if instance.compress_media:
#         instance.compress_media.delete(save=False)