from django.urls import path
from . import views

urlpatterns = [
        path('', views.index, name="index"),
        
        # AJAX
        path('snap_image/', views.snap_image, name='snap_image'),

]