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
        filename= getattr(file, 'name', None)
        mimo= file.content_type
      
        file_type= "photo" if mimo.startswith("image") else "video"
        
        
        media= Media.objects.create(
            user = self.context["request"].user,
            mime_type= mimo,
            file_type= file_type,
            **validated_data ,
        )
        
        if media.is_photo:
            compress.image_compress.delay(media.id)
        else:
            compress.video_compress.delay(media.id)
        
            
   
        
        return media
      
            
      

class Mediaserlizer(serializers.ModelSerializer):
    
    class Meta:
        model = Media
        fields= ['file_type','mime_type',"file","title",'user']
