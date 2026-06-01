from rest_framework.response import Response 
from rest_framework import status
from apps.upload.models import Media
from celery import shared_task

@shared_task
def DeletedMultiple_media(media_uuid :list,user_uuid:str):
    print(media_uuid)
    succuss=[]
    fail= []
    try:
        media= Media.objects.filter(uuid__in=media_uuid,user__uuid=user_uuid) 
        print(media)
    except Exception as e:
        return (f"error{str(e)}")
    for m in media:
        try:
            m.is_deleted= True
            m.save(update_fields=['is_deleted']) 
            succuss.append({
                "uuid":m.uuid,
                "name":m.file.name,
                "file_type":m.file_type
            })
        except Exception as e:
            fail.append({
                "uuid":m.uuid,
                "name":m.file.name,
                "file_type":m.file_type
            })
    print(succuss)
    print(fail)
            
    return ({
      
        "succuss":len(succuss),
        "fail":len(fail),
        
    })
        

    
    