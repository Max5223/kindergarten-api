from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.models import User
from datetime import date

from .models import Group, Child, Attendance
from .serializers import (
    GroupSerializer, ChildSerializer, ChildListSerializer,
    AttendanceSerializer, UserSerializer
)


# Пагинация
class StandardPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


# ViewSet для групп
class GroupViewSet(viewsets.ModelViewSet):
    queryset = Group.objects.all().order_by('-created_at')
    serializer_class = GroupSerializer
    permission_classes = [IsAuthenticated]  # DRF сам проверит токен
    pagination_class = StandardPagination
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['name', 'teacher']
    ordering_fields = ['name', 'age_from', 'created_at']
    
    @action(detail=True, methods=['get'])
    def children(self, request, pk=None):
        group = self.get_object()
        children = group.children.all()
        serializer = ChildListSerializer(children, many=True)
        return Response(serializer.data)


# ViewSet для детей
class ChildViewSet(viewsets.ModelViewSet):
    queryset = Child.objects.all().order_by('-created_at')
    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['gender', 'group']
    search_fields = ['first_name', 'last_name', 'parent_name', 'parent_phone']
    ordering_fields = ['last_name', 'birth_date', 'created_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ChildListSerializer
        return ChildSerializer
    
    @action(detail=True, methods=['get'])
    def attendance(self, request, pk=None):
        child = self.get_object()
        attendances = child.attendances.all().order_by('-date')
        serializer = AttendanceSerializer(attendances, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_attendance(self, request, pk=None):
        child = self.get_object()
        attendance_date = request.data.get('date', str(date.today()))
        status = request.data.get('status', 'PRESENT')
        note = request.data.get('note', '')
        
        attendance, created = Attendance.objects.get_or_create(
            child=child,
            date=attendance_date,
            defaults={'status': status, 'note': note}
        )
        
        if not created:
            attendance.status = status
            attendance.note = note
            attendance.save()
        
        serializer = AttendanceSerializer(attendance)
        return Response(serializer.data)


# ViewSet для посещаемости
class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.all().order_by('-date')
    serializer_class = AttendanceSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['child', 'status', 'date']
    search_fields = ['child__first_name', 'child__last_name', 'note']
    ordering_fields = ['date', 'created_at']


# ViewSet для пользователей
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    
    def get_permissions(self):
        if self.action == 'create':
            return [AllowAny()]
        return [IsAuthenticated()]