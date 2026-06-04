from django.urls import path
from .views import UpdateProfileApI,GetProfile

urlpatterns = [
    path("update/",UpdateProfileApI.as_view(),name= "profile_update"),
    path("Userprofile/",GetProfile,name= "userprofile")
    
]