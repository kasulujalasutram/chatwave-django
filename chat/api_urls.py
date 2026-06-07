from django.urls import path
from .api_views import MessageListCreateAPIView, OnlineUsersAPIView
 
urlpatterns = [
    path('messages/', MessageListCreateAPIView.as_view(), name='api-messages'),
    path('online/',   OnlineUsersAPIView.as_view(),       name='api-online'),
]