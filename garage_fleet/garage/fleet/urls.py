from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('vehicles/', views.vehicle_list, name='vehicle_list'),
    path('vehicles/add/', views.vehicle_add, name='vehicle_add'),
    path('vehicles/<int:pk>/edit/', views.vehicle_edit, name='vehicle_edit'),
    path('vehicles/<int:pk>/delete/', views.vehicle_delete, name='vehicle_delete'),

    path('drivers/', views.driver_list, name='driver_list'),
    path('drivers/add/', views.driver_add, name='driver_add'),
    path('drivers/<int:pk>/edit/', views.driver_edit, name='driver_edit'),
    path('drivers/<int:pk>/delete/', views.driver_delete, name='driver_delete'),

    path('waybills/', views.waybill_list, name='waybill_list'),
    path('waybills/add/', views.waybill_add, name='waybill_add'),
    path('waybills/<int:pk>/', views.waybill_detail, name='waybill_detail'),
    path('waybills/<int:pk>/delete/', views.waybill_delete, name='waybill_delete'),

    path('api/vehicle-last-data/', views.get_vehicle_last_data, name='vehicle_last_data'),

    path('report/', views.report, name='report'),
    path('report/csv/', views.report_csv, name='report_csv'),
]
