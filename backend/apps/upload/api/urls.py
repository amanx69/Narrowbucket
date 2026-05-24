from django.urls import path
from .views import UplodeMedia ,getSingleMedia,DeleteMedia,ListMedia


urlpatterns = [
    path("upload/",UplodeMedia.as_view(),name= "media_uplode"),
    path("media/<int:pk>/",getSingleMedia.as_view(),name= "media_detiles"),
    path("deleted/<int:id>/",DeleteMedia.as_view(),name= "deleted_media"),
    path("all-media/",ListMedia.as_view(),name= "all_media")  
    
      
]