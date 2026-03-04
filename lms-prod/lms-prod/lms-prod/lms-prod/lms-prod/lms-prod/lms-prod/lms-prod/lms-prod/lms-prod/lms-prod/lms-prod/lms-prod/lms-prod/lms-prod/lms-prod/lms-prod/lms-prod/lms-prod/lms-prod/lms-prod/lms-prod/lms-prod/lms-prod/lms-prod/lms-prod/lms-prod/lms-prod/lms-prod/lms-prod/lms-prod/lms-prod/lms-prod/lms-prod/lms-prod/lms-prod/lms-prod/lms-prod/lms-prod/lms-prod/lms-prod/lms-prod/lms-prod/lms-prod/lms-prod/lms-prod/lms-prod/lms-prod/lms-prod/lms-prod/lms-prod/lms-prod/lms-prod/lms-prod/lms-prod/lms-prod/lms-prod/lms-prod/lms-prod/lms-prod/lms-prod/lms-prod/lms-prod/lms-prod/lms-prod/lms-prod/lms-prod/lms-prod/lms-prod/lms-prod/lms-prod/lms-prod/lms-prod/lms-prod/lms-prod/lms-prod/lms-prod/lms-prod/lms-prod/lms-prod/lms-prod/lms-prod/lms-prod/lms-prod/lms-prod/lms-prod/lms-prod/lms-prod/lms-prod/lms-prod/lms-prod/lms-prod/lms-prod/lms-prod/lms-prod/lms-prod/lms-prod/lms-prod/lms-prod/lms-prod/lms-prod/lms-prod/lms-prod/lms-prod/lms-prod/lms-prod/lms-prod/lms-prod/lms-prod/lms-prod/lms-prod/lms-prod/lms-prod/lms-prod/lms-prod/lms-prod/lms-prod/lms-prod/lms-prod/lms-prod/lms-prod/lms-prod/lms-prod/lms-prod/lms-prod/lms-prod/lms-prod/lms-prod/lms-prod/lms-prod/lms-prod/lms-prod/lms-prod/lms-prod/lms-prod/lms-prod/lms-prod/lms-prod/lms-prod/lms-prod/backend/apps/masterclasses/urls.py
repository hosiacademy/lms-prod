# apps/masterclasses/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'masterclasses'

router = DefaultRouter()
router.register(r'', views.MasterclassViewSet, basename='masterclass')

urlpatterns = [
    path('', include(router.urls)),
]
