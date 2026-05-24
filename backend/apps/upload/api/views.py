from rest_framework.views import APIView
from rest_framework import status
from .serlizer import UplodeMediaSerlizer ,Mediaserlizer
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
@method_decorator(
    ratelimit(key="user", rate="30/h", method="POST", block=True),
    name="dispatch"
)
class UplodeMedia(APIView):
    permission_classes=[IsAuthenticated]
    parser_classes     = [MultiPartParser, FormParser]
    def post(self,request):
        ser= UplodeMediaSerlizer(data=request.data, context={'request': request})
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response({
            "messgae":"media uplode done"   
        },status.HTTP_201_CREATED)


#! get single media
class getSingleMedia(RetrieveAPIView):
    serializer_class= Mediaserlizer
    permission_classes= [IsAuthenticated,IsOwner]
    lookup_field='pk'
    
    def get_queryset(self): 
        return Media.objects.filter(user= self.request.user)
    
    
    #! deleted views
class DeleteMedia(APIView):
    permission_classes=[IsAuthenticated,IsOwner]

    def delete(self,request,id):
        media= get_object_or_404(Media,id=id)
        if media.user!=request.user:
            return Response({"memssage":"only deleted own media"},status=status.HTTP_400_BAD_REQUEST)
        title= media.title
        media.delete()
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
    
    
    
      
    
    

        
    
  