from rest_framework import serializers
from ..models import Media
from core.validators import (
    ALLOWED_IMAGE_TYPES,
    ALLOWED_VIDEO_TYPES,
    ALLOWED_TYPES,
    MAX_IMAGE_SIZE,
    MAX_VIDEO_SIZE
)
from ..service import compress
import os

class UplodeMediaSerlizer(serializers.ModelSerializer):
    
    class Meta:
        model= Media
        fields= ["file",'file_type','user',"thumbnail","mime_type",'uploaded_at','title']
        read_only_fields = [
            "file_type", "mime_type",
         "thumbnail", "uploaded_at",'user'
        ]
        
    def validate_title(self, title):
        import re
        if len(title) > 255:
            raise serializers.ValidationError(
                "Title must be 255 "
            )
            
        if title and re.search(r"[<>{}\\]", title):
            raise serializers.ValidationError(
                "in title not allow spacial charecter"
            )
        return title
            
        
        
    def validate_file(self, file):
        
        if not file:    
            raise serializers.ValidationError("file must be importent")
        
        if file.content_type not in ALLOWED_TYPES:
            raise serializers.ValidationError(
                f"this {file.content_type} not allow only allow image and video "
            )
            
        if file.content_type in ALLOWED_IMAGE_TYPES: 
            if file.size >MAX_IMAGE_SIZE:
                raise serializers.ValidationError("image size to long only allow 10 mb")
            
        if file.content_type in ALLOWED_VIDEO_TYPES:
            
            if file.size>MAX_VIDEO_SIZE:
                raise serializers.ValidationError("video size to long")
            
        allowed_extensions = [
            ".jpg", ".jpeg", ".png",
            ".gif", ".webp",
            ".mp4", ".webm", ".ogg", ".mov"
        ]
        ext = os.path.splitext(file.name)[1].lower()
        if ext not in allowed_extensions:
            raise serializers.ValidationError(
                f"'{ext}' extension not allow"
            )

        return file
    

    def create(self, validated_data):
        file = validated_data["file"]
        mimo= file.content_type
      
        file_type= "photo" if mimo.startswith("image") else "video"
        
        
        media= Media.objects.create(
            user = self.context["request"].user,
            mime_type= mimo,
            file_type= file_type,
            **validated_data ,
        )
        
        if media.is_photo:
            try:
                compress.image_compress.delay(media.uuid)
            except Exception as e:
                raise serializers.ValidationError("somthing went wrong")
            
        else:
            compress.video_compress.delay(media.uuid)
        return media
      
            
      

class Mediaserlizer(serializers.ModelSerializer):
    
    class Meta:
        model = Media
        fields= ['file_type','mime_type',"file","title",'user']


#! bulk uplode serlizers

class UplodeMultipleFile(serializers.Serializer):
    
    files= serializers.ListField(
        child= serializers.FileField(),
        max_length=5,
        min_length=1
        
    )
    title= serializers.CharField()
    
    def validate_files(self,files):
        error=[]
        if not files:
            raise serializers.ValidationError("please slected atleast 1 file")
        
        for index ,file in enumerate(files):
            
            if file.content_type not in ALLOWED_TYPES:
                error.append(f"{index+1}this{file.name} file type not alloewd")
            
            if file.content_type in ALLOWED_IMAGE_TYPES: 
                if file.size >MAX_IMAGE_SIZE:
                    error.append(f"{index+1}image {file.name}size to long only allow 10 mb")
            
            if file.content_type in ALLOWED_VIDEO_TYPES:
            
                if file.size>MAX_VIDEO_SIZE:
                    error.append(f"{index+1}video{file.name} size to long")
        if error:
            
            raise serializers.ValidationError(error)
        
        return files  
    
    
    def create(self, validated_data):
        files= validated_data['files']
        user= self.context["request"].user
        success=[],failed=[],media_q=[]
        for media in files:
            mimo= media.content_type
            file_type= "photo"if mimo.startswith("image")else "video"
            title= media.name
            
            try:
                media_q.append(Media(
                    user=user,
                    mime_type= mimo,
                    file=media,
                    file_type= file_type,
                    title= title,
                    
                    
                ))   
            except Exception as e:
                failed.append({
                    "file":media.name,
                    "error":str(e)
                })
        create= Media.objects.bulk_create(media_q)
        print(create)
        
        
        for m in create:
            
            if m.is_photo:
                compress.image_compress.delay(m.uuid)
            else:
                compress.video_compress.delay(m.uuid)
                
            success.append({
                "id":m.uuid,
                "file_typr":m.file_type,
            })
        return {
            "success":success,
            "fail":failed
        }
                
                
                
            
import uuid       
            
class ValidateUuid(serializers.Serializer):
    uuid= serializers.ListField(
        child= serializers.UUIDField(),
        max_length= 10,
        min_length=1,
    )
    
    
    def validate_uuid(self, value):
        uuids = list(set(value))
        
        if not uuids:
            raise serializers.ValidationError("At least one UUID is required.")
        
      
        for uid in uuids:
            try:
                uuid.UUID(str(uid))
            except ValueError:
                raise serializers.ValidationError(f"Invalid UUID: {uid}")
        
        return uuids
        
        

  