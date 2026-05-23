from django import forms
from .models import Vehicle, Driver, Waybill


class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = ['brand', 'license_plate', 'vehicle_type', 'vin', 'year', 'fuel_type', 'driver']
        widgets = {
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например: КамАЗ 5490'}),
            'license_plate': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'А123БВ 77'}),
            'vehicle_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Грузовой, легковой, автобус...'}),
            'vin': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '17 символов'}),
            'year': forms.NumberInput(attrs={'class': 'form-control', 'min': 1990, 'max': 2030}),
            'fuel_type': forms.Select(attrs={'class': 'form-select'}),
            'driver': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'brand': 'Марка автомобиля',
            'license_plate': 'Государственный номер',
            'vehicle_type': 'Тип автомобиля',
            'vin': 'VIN',
            'year': 'Год выпуска',
            'fuel_type': 'Вид топлива',
            'driver': 'Закреплённый водитель',
        }


class DriverForm(forms.ModelForm):
    class Meta:
        model = Driver
        fields = ['full_name', 'license_series', 'license_number', 'license_valid_until', 'birth_date']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Иванов Иван Иванович'}),
            'license_series': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '77 ВА'}),
            'license_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '123456'}),
            'license_valid_until': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'birth_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
        labels = {
            'full_name': 'ФИО водителя',
            'license_series': 'Серия водительского удостоверения',
            'license_number': 'Номер водительского удостоверения',
            'license_valid_until': 'Действительно до',
            'birth_date': 'Дата рождения',
        }


class WaybillForm(forms.ModelForm):
    class Meta:
        model = Waybill
        fields = ['vehicle', 'date', 'waybill_number', 'fuel_before', 'odometer_before',
                  'km_driven', 'fuel_received', 'fuel_spent']
        widgets = {
            'vehicle': forms.Select(attrs={'class': 'form-select', 'id': 'vehicle-select'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'waybill_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Номер путевого листа'}),
            'fuel_before': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'readonly': True}),
            'odometer_before': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'readonly': True}),
            'km_driven': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'id': 'km-driven'}),
            'fuel_received': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'id': 'fuel-received'}),
            'fuel_spent': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'id': 'fuel-spent'}),
        }
        labels = {
            'vehicle': 'Государственный номер автомобиля',
            'date': 'Дата',
            'waybill_number': 'Номер путевого листа',
            'fuel_before': 'Остаток топлива перед выездом (л)',
            'odometer_before': 'Показания одометра перед выездом (км)',
            'km_driven': 'Пройдено километров',
            'fuel_received': 'Получено топлива (л)',
            'fuel_spent': 'Израсходовано топлива (л)',
        }


class ReportForm(forms.Form):
    date_from = forms.DateField(
        label='Дата начала периода',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    date_to = forms.DateField(
        label='Дата конца периода',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
