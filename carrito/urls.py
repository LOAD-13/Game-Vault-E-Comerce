from django.urls import path
from . import views

app_name = 'carrito'

urlpatterns = [
    path('', views.ver_carrito, name='ver'),
    path('agregar/<int:juego_id>/', views.agregar_al_carrito, name='agregar'),
    path('eliminar/<int:item_id>/', views.eliminar_del_carrito, name='eliminar'),
    path('limpiar/', views.limpiar_carrito, name='limpiar'),
    path('checkout/', views.checkout, name='checkout')  # Quitar hasta implementar
]
