from rest_framework.response import Response
from rest_framework.views import APIView
from .serlizer import SignupSerlizer, Loginserlizer
from rest_framework import status
from ..service import gernatejwt
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator

#! signup view


class SignupView(APIView):
    permission_classes=[]
    
    @method_decorator(ratelimit(key="ip", rate="7/h", method="POST"))
    def post(self,request):
        
        ser= SignupSerlizer(data= request.data)
        ser.is_valid(raise_exception=True)
        user= ser.save()
        token= gernatejwt.get_token(user)
        return Response({
            "message":"user create done",
            "token":token,
            "uuid":user.uuid
           
        },status.HTTP_201_CREATED)
 
  
  
#! Login views

class Loginview(APIView):
    permission_classes=[]
    @method_decorator(ratelimit(key="ip", rate="4/h", method="POST"))
    def post(self,request):
        ser=Loginserlizer(data=request.data)
        ser.is_valid(raise_exception=True)
        user= ser.validated_data['user']
        print(user)
        token=gernatejwt.get_token(user)
        return Response({
            "message":"Login done",
            "refresh":token['refresh'],
            "access":token['access'],
            "user":{
                "email":user.email,
                "id":user.uuid
            }
        },status.HTTP_200_OK)