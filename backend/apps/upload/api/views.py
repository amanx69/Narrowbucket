from rest_framework.views import APIView
from rest_framework import status
from .serlizer import UplodeMediaSerlizer ,Mediaserlizer , UplodeMultipleFile
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import FormParser ,MultiPartParser
from rest_framework.generics import RetrieveAPIView, ListAPIView
from ..permisson import IsOwner
from ..models import Media
from django.shortcuts import get_object_or_404
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator

#! uplode view
class UplodeMedia(APIView):
    permission_classes=[IsAuthenticated]
    parser_classes= [MultiPartParser, FormParser]
    @method_decorator(ratelimit(key="user",rate="20/h",method="post",block=True))
    def post(self,request)-> Response:
        print(request.user.uuid)
        ser= UplodeMediaSerlizer(data=request.data, context={'request': request})
        ser.is_valid(raise_exception=True)
        media=ser.save()
        return Response({
            "messgae":"media uplode done!",   
            "uuid":media.uuid
        },status.HTTP_201_CREATED)


#! get single media
class getSingleMedia(RetrieveAPIView):
    serializer_class= Mediaserlizer
    permission_classes= [IsAuthenticated,IsOwner]
    lookup_field='uuid'
    
    def get_queryset(self): 
        return Media.objects.filter(user= self.request.user)
    
    
    #! deleted views
class DeleteMedia(APIView):
    permission_classes=[IsAuthenticated,IsOwner]

    def delete(self,request,uuid)->Response:
        media= get_object_or_404(Media,uuid=uuid)
        if media.user!=request.user:
            return Response({"memssage":"only deleted own media"},status=status.HTTP_400_BAD_REQUEST)
        title= media.title
        media.is_deleted =True
        media.save(update_fields=['is_deleted'])
        print(media.is_deleted)
        return Response({"message":f"{title} image deleted successfully"},status=status.HTTP_200_OK)
        
    
    #! list all user uplode video and photos
class ListMedia(ListAPIView):
    serializer_class= Mediaserlizer
    permission_classes= [IsAuthenticated]
    
    def get_queryset(self):
        qs = Media.objects.filter(user=self.request.user)
        file_type = file_type = self.request.query_params.get("type") 

   
        if file_type in ["photo", "video"]:
            qs = qs.filter(file_type=file_type)

        return qs
    
    
class MultipleFileUplode(APIView):
    
    permission_classes=[IsAuthenticated]
    parser_classes= [MultiPartParser, FormParser]
    @method_decorator(ratelimit(key="user",rate="20/h",method="post",block=True))
    def post(self,request)-> Response:
        ser= UplodeMultipleFile( data={"files": request.FILES.getlist("files")},
            context = {"request": request})
        
        if not ser.is_valid(raise_exception=True):
            return Response("somthing went wrong",status=status.HTTP_400_BAD_REQUEST)
        
        result= ser.save()
        return Response({
        "message" : f"{len(result['success'])} files upload done",
        "total_uploaded": len(result["success"]),
           
        }, status=status.HTTP_201_CREATED)
        
        
        
        
from ..service import operations   
class MultimediaDeleted(APIView):
    permission_classes=[IsAuthenticated]
    from .serlizer import ValidateUuid
    @method_decorator(ratelimit(key="user",rate="20/h",method="post",block=True))
    def delete(self,request):
        ser= self.ValidateUuid(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors,status=status.HTTP_400_BAD_REQUEST)
        
        uuid= ser.validated_data['uuid']
        print(uuid)
        uuids=[str(u) for u in uuid]
        operations.DeletedMultiple_media.delay(uuids, str(request.user.uuid))
      
        return Response({
            "stutas":"deleted is start",
            
            },status=status.HTTP_200_OK)
        
        
        
        
        
        
        
       
        
      
    
    
    

        
    
  