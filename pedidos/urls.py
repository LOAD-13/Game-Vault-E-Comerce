from django.urls import path
from . import views

app_name = 'pedidos'

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('confirmacion/<str:session_id>/', views.confirmacion, name='confirmacion'),
    path('historial/', views.historial, name='historial'),  # ← AGREGAR ESTA LÍNEA
]
