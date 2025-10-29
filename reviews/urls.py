from django.urls import path
from . import views

app_name = 'reviews'

urlpatterns = [
    path('agregar/<int:juego_id>/', views.agregar_review, name='agregar'),
    path('votar/<int:review_id>/<str:tipo>/', views.votar_review, name='votar'),
]
