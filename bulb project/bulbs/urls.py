from django.urls import path
from . import api_views, views

app_name = 'bulbs'

urlpatterns = [
    path('', views.home, name='home'),
    path('bulbs/', views.bulb_list, name='all_bulbs'),
    path('bulbs/add/', views.add_bulb, name='add_bulb'),
    path('bulbs/<int:pk>/', views.bulb_detail, name='bulb_detail'),
    path('bulbs/<int:pk>/edit/', views.edit_bulb, name='edit_bulb'),
    path('bulbs/<int:pk>/delete/', views.delete_bulb, name='delete_bulb'),

    # REST API endpoints
    path('api/bulbs/', api_views.BulbListCreateAPIView.as_view(), name='api_bulb_list_create'),
    path('api/bulbs/<int:pk>/', api_views.BulbRetrieveUpdateDestroyAPIView.as_view(), name='api_bulb_detail'),
]
