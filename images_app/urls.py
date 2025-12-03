from django.urls import path
from . import views

app_name = 'images_app'

urlpatterns = [
    path('', views.images_list_and_upload, name='images'),
    path('images/', views.images_list_and_upload, name='images'),
    path('image/<int:pk>/', views.image_detail, name='image_detail'),
    path('image/delete/', views.image_delete, name='image_delete'),
]
