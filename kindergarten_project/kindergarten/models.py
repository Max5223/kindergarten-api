from django.db import models
from django.contrib.auth.models import User

# ========== МОДЕЛЬ 1: Группа детского сада ==========
class Group(models.Model):
    """Группа в детском саду"""
    
    name = models.CharField('Название группы', max_length=50)  # "Солнышко", "Звездочки"
    age_from = models.IntegerField('Возраст от (лет)')
    age_to = models.IntegerField('Возраст до (лет)')
    capacity = models.IntegerField('Вместимость (человек)')
    teacher = models.CharField('Воспитатель', max_length=100)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Группа'
        verbose_name_plural = 'Группы'
    
    def __str__(self):
        return f"{self.name} ({self.age_from}-{self.age_to} лет)"


# ========== МОДЕЛЬ 2: Ребенок ==========
class Child(models.Model):
    """Ребенок в детском саду"""
    
    GENDER_CHOICES = [
        ('M', 'Мальчик'),
        ('F', 'Девочка'),
    ]
    
    first_name = models.CharField('Имя', max_length=50)
    last_name = models.CharField('Фамилия', max_length=50)
    patronymic = models.CharField('Отчество', max_length=50, blank=True, null=True)
    birth_date = models.DateField('Дата рождения')
    gender = models.CharField('Пол', max_length=1, choices=GENDER_CHOICES)
    parent_name = models.CharField('Имя родителя', max_length=100)
    parent_phone = models.CharField('Телефон родителя', max_length=20)
    parent_email = models.EmailField('Email родителя', blank=True, null=True)
    address = models.TextField('Адрес проживания')
    medical_info = models.TextField('Медицинская информация', blank=True, null=True)
    photo = models.ImageField('Фото', upload_to='children_photos/', blank=True, null=True)
    
    # Связь с группой (один ребенок может быть в одной группе)
    group = models.ForeignKey(Group, on_delete=models.CASCADE, null=True, verbose_name='Группа', related_name='children')
    
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Ребенок'
        verbose_name_plural = 'Дети'
    
    def __str__(self):
        return f"{self.last_name} {self.first_name}"
    
    @property
    def full_name(self):
        """Полное имя"""
        return f"{self.last_name} {self.first_name} {self.patronymic or ''}".strip()
    
    @property
    def age(self):
        """Возраст ребенка в годах"""
        from datetime import date
        today = date.today()
        return today.year - self.birth_date.year - ((today.month, today.day) < (self.birth_date.month, self.birth_date.day))


# ========== МОДЕЛЬ 3: Посещаемость ==========
class Attendance(models.Model):
    """Учет посещаемости"""
    
    STATUS_CHOICES = [
        ('PRESENT', 'Присутствует'),
        ('ABSENT', 'Отсутствует'),
        ('SICK', 'Болеет'),
        ('VACATION', 'В отпуске'),
    ]
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE, verbose_name='Ребенок', related_name='attendances')
    date = models.DateField('Дата')
    status = models.CharField('Статус', max_length=10, choices=STATUS_CHOICES, default='PRESENT')
    note = models.CharField('Примечание', max_length=200, blank=True, null=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Посещаемость'
        verbose_name_plural = 'Посещаемость'
        unique_together = ['child', 'date']  # У одного ребенка не может быть двух записей на одну дату
    
    def __str__(self):
        return f"{self.child} - {self.date}: {self.get_status_display()}"