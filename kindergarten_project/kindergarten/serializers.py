from rest_framework import serializers
from .models import Group, Child, Attendance
from django.contrib.auth.models import User


# ========== СЕРИАЛИЗАТОР ДЛЯ ГРУППЫ ==========
class GroupSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Group"""
    
    # Дополнительное поле: количество детей в группе
    children_count = serializers.IntegerField(source='children.count', read_only=True)
    
    class Meta:
        model = Group
        fields = ['id', 'name', 'age_from', 'age_to', 'capacity', 'teacher', 'children_count', 'created_at']
        read_only_fields = ['id', 'created_at']


# ========== СЕРИАЛИЗАТОР ДЛЯ РЕБЕНКА (подробный) ==========
class ChildSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Child - подробный вывод"""
    
    # Связи: выводим информацию о группе
    group = GroupSerializer(read_only=True)
    group_id = serializers.PrimaryKeyRelatedField(
        queryset=Group.objects.all(),
        source='group',
        write_only=True,
        required=False,
        allow_null=True
    )
    
    # Дополнительные поля
    full_name = serializers.CharField(read_only=True)
    age = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Child
        fields = [
            'id', 'first_name', 'last_name', 'patronymic', 'full_name',
            'birth_date', 'age', 'gender', 'parent_name', 'parent_phone',
            'parent_email', 'address', 'medical_info', 'photo',
            'group', 'group_id', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


# ========== СЕРИАЛИЗАТОР ДЛЯ РЕБЕНКА (короткий, для списка) ==========
class ChildListSerializer(serializers.ModelSerializer):
    group_name = serializers.CharField(source='group.name', read_only=True)
    group_id = serializers.IntegerField(source='group.id', read_only=True)  # ← ДОБАВИТЬ
    age = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Child
        fields = ['id', 'first_name', 'last_name', 'full_name', 'age', 'gender', 'group_name', 'group_id', 'parent_phone'] 
        read_only_fields = ['id']


# ========== СЕРИАЛИЗАТОР ДЛЯ ПОСЕЩАЕМОСТИ ==========
class AttendanceSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Attendance"""
    
    # Выводим информацию о ребенке
    child = ChildListSerializer(read_only=True)
    child_id = serializers.PrimaryKeyRelatedField(
        queryset=Child.objects.all(),
        source='child',
        write_only=True
    )
    
    # Для вывода статуса по-русски
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Attendance
        fields = ['id', 'child', 'child_id', 'date', 'status', 'status_display', 'note', 'created_at']
        read_only_fields = ['id', 'created_at']


# ========== СЕРИАЛИЗАТОР ДЛЯ ПОЛЬЗОВАТЕЛЯ (для регистрации) ==========
class UserSerializer(serializers.ModelSerializer):
    """Сериализатор для регистрации пользователя"""
    
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'first_name', 'last_name']
        read_only_fields = ['id']
    
    def create(self, validated_data):
        """Создаем пользователя с зашифрованным паролем"""
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        return user