import csv
from datetime import date
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .forms import VehicleForm, DriverForm, WaybillForm, ReportForm
from .models import Vehicle, Driver, Waybill


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Неверный логин или пароль.')
    return render(request, 'fleet/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    vehicles = Vehicle.objects.select_related('driver').all()
    waybills = Waybill.objects.select_related('vehicle', 'driver').order_by('-date', '-id')[:10]
    total_vehicles = vehicles.count()
    total_drivers = Driver.objects.count()
    total_waybills = Waybill.objects.count()
    today_waybills = Waybill.objects.filter(date=date.today()).count()
    context = {
        'vehicles': vehicles,
        'recent_waybills': waybills,
        'total_vehicles': total_vehicles,
        'total_drivers': total_drivers,
        'total_waybills': total_waybills,
        'today_waybills': today_waybills,
    }
    return render(request, 'fleet/dashboard.html', context)


# ─── Vehicles ───────────────────────────────────────────────────────────────

@login_required
def vehicle_list(request):
    vehicles = Vehicle.objects.select_related('driver').all()
    return render(request, 'fleet/vehicle_list.html', {'vehicles': vehicles})


@login_required
def vehicle_add(request):
    if not request.user.is_staff:
        messages.error(request, 'Только администратор может добавлять автомобили.')
        return redirect('vehicle_list')
    form = VehicleForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Автомобиль успешно добавлен.')
        return redirect('vehicle_list')
    return render(request, 'fleet/vehicle_form.html', {'form': form, 'title': 'Добавить автомобиль'})


@login_required
def vehicle_edit(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Только администратор может редактировать автомобили.')
        return redirect('vehicle_list')
    vehicle = get_object_or_404(Vehicle, pk=pk)
    form = VehicleForm(request.POST or None, instance=vehicle)
    if form.is_valid():
        form.save()
        messages.success(request, 'Данные автомобиля обновлены.')
        return redirect('vehicle_list')
    return render(request, 'fleet/vehicle_form.html', {'form': form, 'title': 'Редактировать автомобиль', 'vehicle': vehicle})


@login_required
def vehicle_delete(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Только администратор может удалять автомобили.')
        return redirect('vehicle_list')
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if request.method == 'POST':
        vehicle.delete()
        messages.success(request, 'Автомобиль удалён.')
        return redirect('vehicle_list')
    return render(request, 'fleet/confirm_delete.html', {'object': vehicle, 'type': 'автомобиль'})


# ─── Drivers ────────────────────────────────────────────────────────────────

@login_required
def driver_list(request):
    from datetime import date as _date
    drivers = Driver.objects.all()
    return render(request, 'fleet/driver_list.html', {'drivers': drivers, 'today': _date.today()})


@login_required
def driver_add(request):
    if not request.user.is_staff:
        messages.error(request, 'Только администратор может добавлять водителей.')
        return redirect('driver_list')
    form = DriverForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Водитель успешно добавлен.')
        return redirect('driver_list')
    return render(request, 'fleet/driver_form.html', {'form': form, 'title': 'Добавить водителя'})


@login_required
def driver_edit(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Только администратор может редактировать водителей.')
        return redirect('driver_list')
    driver = get_object_or_404(Driver, pk=pk)
    form = DriverForm(request.POST or None, instance=driver)
    if form.is_valid():
        form.save()
        messages.success(request, 'Данные водителя обновлены.')
        return redirect('driver_list')
    return render(request, 'fleet/driver_form.html', {'form': form, 'title': 'Редактировать водителя', 'driver': driver})


@login_required
def driver_delete(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Только администратор может удалять водителей.')
        return redirect('driver_list')
    driver = get_object_or_404(Driver, pk=pk)
    if request.method == 'POST':
        driver.delete()
        messages.success(request, 'Водитель удалён.')
        return redirect('driver_list')
    return render(request, 'fleet/confirm_delete.html', {'object': driver, 'type': 'водителя'})


# ─── Waybills ───────────────────────────────────────────────────────────────

@login_required
def waybill_list(request):
    waybills = Waybill.objects.select_related('vehicle', 'driver').all()
    return render(request, 'fleet/waybill_list.html', {'waybills': waybills})


@login_required
def waybill_add(request):
    form = WaybillForm(request.POST or None)
    if form.is_valid():
        waybill = form.save(commit=False)
        waybill.created_by = request.user
        # Assign driver from vehicle
        if waybill.vehicle.driver:
            waybill.driver = waybill.vehicle.driver
        waybill.save()
        messages.success(request, f'Путевой лист №{waybill.waybill_number} успешно добавлен.')
        return redirect('waybill_list')
    return render(request, 'fleet/waybill_form.html', {'form': form, 'title': 'Новый путевой лист'})


@login_required
def waybill_detail(request, pk):
    waybill = get_object_or_404(Waybill, pk=pk)
    return render(request, 'fleet/waybill_detail.html', {'waybill': waybill})


@login_required
def waybill_delete(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Только администратор может удалять путевые листы.')
        return redirect('waybill_list')
    waybill = get_object_or_404(Waybill, pk=pk)
    if request.method == 'POST':
        waybill.delete()
        messages.success(request, 'Путевой лист удалён.')
        return redirect('waybill_list')
    return render(request, 'fleet/confirm_delete.html', {'object': waybill, 'type': 'путевой лист'})


# ─── AJAX ───────────────────────────────────────────────────────────────────

@login_required
def get_vehicle_last_data(request):
    vehicle_id = request.GET.get('vehicle_id')
    if not vehicle_id:
        return JsonResponse({'error': 'No vehicle'}, status=400)
    try:
        vehicle = Vehicle.objects.get(pk=vehicle_id)
    except Vehicle.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)
    last = vehicle.get_last_waybill()
    if last:
        return JsonResponse({
            'fuel_before': str(last.fuel_after),
            'odometer_before': str(last.odometer_after),
            'has_data': True,
        })
    return JsonResponse({'has_data': False})


# ─── Report ─────────────────────────────────────────────────────────────────

@login_required
def report(request):
    if not request.user.is_staff:
        messages.error(request, 'Только администратор может просматривать отчёты.')
        return redirect('dashboard')

    form = ReportForm(request.GET or None)
    report_data = []

    if form.is_valid():
        date_from = form.cleaned_data['date_from']
        date_to = form.cleaned_data['date_to']

        vehicles = Vehicle.objects.all()
        for vehicle in vehicles:
            waybills_in_period = vehicle.waybills.filter(date__gte=date_from, date__lte=date_to).order_by('date', 'id')
            if not waybills_in_period.exists():
                continue

            first_wb = waybills_in_period.first()
            last_wb = waybills_in_period.last()

            fuel_start = first_wb.fuel_before
            odometer_start = first_wb.odometer_before
            fuel_received = sum(wb.fuel_received for wb in waybills_in_period)
            fuel_spent = sum(wb.fuel_spent for wb in waybills_in_period)
            fuel_end = last_wb.fuel_after
            odometer_end = last_wb.odometer_after
            km_driven = odometer_end - odometer_start

            report_data.append({
                'vehicle': vehicle,
                'fuel_start': fuel_start,
                'fuel_received': fuel_received,
                'fuel_spent': fuel_spent,
                'fuel_end': fuel_end,
                'odometer_start': odometer_start,
                'km_driven': km_driven,
                'odometer_end': odometer_end,
            })

    return render(request, 'fleet/report.html', {
        'form': form,
        'report_data': report_data,
    })


@login_required
def report_csv(request):
    if not request.user.is_staff:
        return HttpResponse(status=403)

    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')

    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="report_{date_from}_{date_to}.csv"'
    response.write('\ufeff')  # BOM for Excel

    writer = csv.writer(response, delimiter=';')
    writer.writerow([
        'Автомобиль', 'Гос. номер',
        'Топливо нач. (л)', 'Получено (л)', 'Израсходовано (л)', 'Топливо кон. (л)',
        'Одометр нач. (км)', 'Пройдено (км)', 'Одометр кон. (км)'
    ])

    vehicles = Vehicle.objects.all()
    for vehicle in vehicles:
        waybills_in_period = vehicle.waybills.filter(date__gte=date_from, date__lte=date_to).order_by('date', 'id')
        if not waybills_in_period.exists():
            continue
        first_wb = waybills_in_period.first()
        last_wb = waybills_in_period.last()
        fuel_received = sum(wb.fuel_received for wb in waybills_in_period)
        fuel_spent = sum(wb.fuel_spent for wb in waybills_in_period)
        odometer_start = first_wb.odometer_before
        odometer_end = last_wb.odometer_after
        writer.writerow([
            vehicle.brand, vehicle.license_plate,
            first_wb.fuel_before, fuel_received, fuel_spent, last_wb.fuel_after,
            odometer_start, odometer_end - odometer_start, odometer_end,
        ])

    return response

