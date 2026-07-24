from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="home"),
    path("chat/", views.chat_api, name="chat_api"),
    # path("api/chat/", views.chat_api, name="chat_api"),
]