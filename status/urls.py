from django.urls import path
from .views import printer_status

urlpatterns = [
    path('printer-status/', printer_status),
]