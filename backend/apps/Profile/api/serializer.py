from ..models import Profile
from rest_framework import serializers



class ProfileUpdateSerializer(serializers.ModelSerializer):
    
    class Meta:
        model= Profile
        fields=["profile_pic","username","bio","phone","location"]
        
        
        
        
        
        
class UserProfileSerializer(serializers.ModelSerializer):
    
    class Meta:
        model= Profile
        fields=["profile_pic","username","bio","phone","location"]
        