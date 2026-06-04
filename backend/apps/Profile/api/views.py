from rest_framework.generics import UpdateAPIView
from rest_framework import status
from rest_framework.response import Response
from ..models import Profile
from .serializer import ProfileUpdateSerializer ,UserProfileSerializer
from apps.users.models import User
from rest_framework.decorators import api_view ,permission_classes
from rest_framework.permissions import IsAuthenticated
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator
from django.shortcuts import get_object_or_404
from core import premission



#! prfoile update api
@method_decorator(
    ratelimit(key="user", rate="5/m", method="PATCH", block=True),
    name="dispatch"
)
class UpdateProfileApI(UpdateAPIView):
    queryset= Profile.objects.all()
    serializer_class= ProfileUpdateSerializer
    permission_classes=[IsAuthenticated,premission.IsOwner]
    http_method_names=['patch']

    def get_object(self):
        return  User.objects.select_related('profile').get(id=self.request.user.id).profile
    def perform_update(self, serializer):
        serializer.save()
        
        
   #! return userprofile     
@api_view(['GET'])  
@permission_classes([IsAuthenticated])
def GetProfile(request):
    userprofile= get_object_or_404(Profile,user= request.user)
    ser = UserProfileSerializer(
        instance = userprofile,
        context  = {"request": request} 
    )

    return Response({
        "data":ser.data,
    },status=status.HTTP_200_OK)
    
    

    