from django.urls import path
from . import views

app_name = 'juegos'

urlpatterns = [
    path('', views.home, name='home'),
    path('catalogo/', views.catalogo, name='catalogo'),
    path('juego/<slug:slug>/', views.detalle, name='detalle'),
]
