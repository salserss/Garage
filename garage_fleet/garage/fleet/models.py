from django.db import models
from django.contrib.auth.models import User


FUEL_CHOICES = [
    ('АИ-92', 'АИ-92'),
    ('АИ-95', 'АИ-95'),
    ('АИ-98', 'АИ-98'),
    ('ДТ', 'Дизельное топливо (ДТ)'),
]


class Driver(models.Model):
    full_name = models.CharField('ФИО водителя', max_length=200)
    license_series = models.CharField('Серия ВУ', max_length=10)
    license_number = models.CharField('Номер ВУ', max_length=20)
    license_valid_until = models.DateField('Действительно до')
    birth_date = models.DateField('Дата рождения')
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='driver_profile')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Водитель'
        verbose_name_plural = 'Водители'
        ordering = ['full_name']

    def __str__(self):
        return self.full_name

    @property
    def license_full(self):
        return f"{self.license_series} {self.license_number}"


class Vehicle(models.Model):
    brand = models.CharField('Марка автомобиля', max_length=100)
    license_plate = models.CharField('Государственный номер', max_length=20, unique=True)
    vehicle_type = models.CharField('Тип автомобиля', max_length=100)
    vin = models.CharField('VIN', max_length=17, unique=True)
    year = models.PositiveIntegerField('Год выпуска')
    fuel_type = models.CharField('Вид топлива', max_length=10, choices=FUEL_CHOICES)
    driver = models.ForeignKey(Driver, on_delete=models.SET_NULL, null=True, blank=True,
                               verbose_name='Закреплённый водитель', related_name='vehicles')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Автомобиль'
        verbose_name_plural = 'Автомобили'
        ordering = ['license_plate']

    def __str__(self):
        return f"{self.brand} ({self.license_plate})"

    def get_last_waybill(self):
        return self.waybills.order_by('-date', '-id').first()


class Waybill(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='waybills', verbose_name='Автомобиль')
    driver = models.ForeignKey(Driver, on_delete=models.SET_NULL, null=True, related_name='waybills', verbose_name='Водитель')
    date = models.DateField('Дата')
    waybill_number = models.CharField('Номер путевого листа', max_length=50)
    fuel_before = models.DecimalField('Остаток топлива перед выездом (л)', max_digits=8, decimal_places=2)
    odometer_before = models.DecimalField('Показания одометра перед выездом (км)', max_digits=10, decimal_places=1)
    km_driven = models.DecimalField('Пройдено километров', max_digits=8, decimal_places=1)
    fuel_received = models.DecimalField('Получено топлива (л)', max_digits=8, decimal_places=2, default=0)
    fuel_spent = models.DecimalField('Израсходовано топлива (л)', max_digits=8, decimal_places=2)
    fuel_after = models.DecimalField('Остаток топлива после рейса (л)', max_digits=8, decimal_places=2)
    odometer_after = models.DecimalField('Показания одометра после рейса (км)', max_digits=10, decimal_places=1)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_waybills')

    class Meta:
        verbose_name = 'Путевой лист'
        verbose_name_plural = 'Путевые листы'
        ordering = ['-date', '-id']

    def save(self, *args, **kwargs):
        self.fuel_after = self.fuel_before + self.fuel_received - self.fuel_spent
        self.odometer_after = self.odometer_before + self.km_driven
        super().save(*args, **kwargs)

    def __str__(self):
        return f"ПЛ №{self.waybill_number} — {self.vehicle} ({self.date})"
