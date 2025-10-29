from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from juegos.models import Juego
from .models import Carrito, ItemCarrito
from pedidos.models import Pedido

@login_required
def ver_carrito(request):
    carrito, created = Carrito.objects.get_or_create(usuario=request.user)
    items = carrito.items.select_related('juego').all()
    context = {
        'carrito': carrito,
        'items': items
    }
    return render(request, 'carrito/ver.html', context)

@login_required
def agregar_al_carrito(request, juego_id):
    juego = get_object_or_404(Juego, id=juego_id, disponible=True)
    
    # Validar si usuario ya tiene el juego comprado
    comprado = Pedido.objects.filter(
        usuario=request.user,
        estado='pagado',
        items__juego=juego
    ).exists()
    if comprado:
        messages.warning(request, "Ya tienes este juego en tu biblioteca.")
        return redirect('juegos:detalle', slug=juego.slug)
    
    carrito, created = Carrito.objects.get_or_create(usuario=request.user)
    
    # Validar duplicados en carrito
    if carrito.items.filter(juego=juego).exists():
        messages.info(request, "El juego ya está en tu carrito.")
        return redirect('carrito:ver')
    
    ItemCarrito.objects.create(carrito=carrito, juego=juego)
    messages.success(request, f"'{juego.nombre}' agregado al carrito.")
    return redirect('carrito:ver')

@login_required
def eliminar_del_carrito(request, item_id):
    carrito = get_object_or_404(Carrito, usuario=request.user)
    item = get_object_or_404(ItemCarrito, id=item_id, carrito=carrito)
    nombre_juego = item.juego.nombre
    item.delete()
    messages.success(request, f"'{nombre_juego}' eliminado del carrito.")
    return redirect('carrito:ver')

@login_required
def limpiar_carrito(request):
    carrito, created = Carrito.objects.get_or_create(usuario=request.user)
    total = carrito.items.count()
    carrito.items.all().delete()
    messages.success(request, f"Se eliminaron {total} juegos del carrito.")
    return redirect('carrito:ver')

def checkout(request):
    return HttpResponse("Funcionalidad de checkout pendiente de implementación.")
