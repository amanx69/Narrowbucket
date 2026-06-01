from django.urls import path
from .views import UplodeMedia ,getSingleMedia,DeleteMedia,ListMedia,MultipleFileUplode,MultimediaDeleted


urlpatterns = [
    path("upload/",UplodeMedia.as_view(),name= "media_uplode"),
    path("media/<str:uuid>/",getSingleMedia.as_view(),name= "media_detiles"),
    path("deleted/<str:uuid>/",DeleteMedia.as_view(),name= "deleted_media"),
    path("all-media/",ListMedia.as_view(),name= "all_media") , 
    path("Multiuplode/",MultipleFileUplode.as_view(),name= "multimedia_uplode"),
    path("Multideleted/",MultimediaDeleted.as_view(),name= "MUltideleted")
    
    
      
]