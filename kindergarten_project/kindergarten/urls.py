from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import GroupViewSet, ChildViewSet, AttendanceViewSet, UserViewSet

router = DefaultRouter()
router.register(r'groups', GroupViewSet, basename='group')
router.register(r'children', ChildViewSet, basename='child')
router.register(r'attendance', AttendanceViewSet, basename='attendance')
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    path('', include(router.urls)),
]