import stripe
from django.conf import settings
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from carrito.models import Carrito
from pedidos.models import Pedido, ItemPedido

stripe.api_key = settings.STRIPE_SECRET_KEY

@login_required
def checkout(request):
    carrito = Carrito.objects.filter(usuario=request.user).first()
    if not carrito or carrito.total_items == 0:
        return redirect('carrito:ver')
    
    # Crear pedido pendiente, para guardar y usar en webhook
    pedido = Pedido.objects.create(
        usuario=request.user,
        estado='pendiente',
        subtotal=carrito.subtotal,
        total=carrito.total,
    )
    
    # Crear items del pedido
    for item_carrito in carrito.items.all():
        ItemPedido.objects.create(
            pedido=pedido,
            juego=item_carrito.juego,
            precio=item_carrito.precio_unitario,
        )
    
    # Construir line_items para Stripe
    line_items = []
    for item_pedido in pedido.items.all():
        line_items.append({
            'price_data': {
                'currency': 'usd',  # Ajustar según moneda
                'product_data': {
                    'name': item_pedido.juego.nombre,
                    'images': [request.build_absolute_uri(item_pedido.juego.cover.url)] if item_pedido.juego.cover else [],
                },
                'unit_amount': int(item_pedido.precio * 100),  # USD en centavos
            },
            'quantity': 1,
        })
    
    # Crear sesión de checkout Stripe
    checkout_session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=line_items,
        mode='payment',
        success_url=request.build_absolute_uri('/pedidos/confirmacion/{CHECKOUT_SESSION_ID}/'),
        cancel_url=request.build_absolute_uri('/carrito/'),
        metadata={'pedido_id': pedido.id},
    )
    
    # Guardar session_id
    pedido.stripe_session_id = checkout_session.id
    pedido.save()
    
    return redirect(checkout_session.url)

from django.shortcuts import get_object_or_404

@login_required
def confirmacion(request, session_id):
    pedido = get_object_or_404(Pedido, stripe_session_id=session_id, usuario=request.user)
    return render(request, 'pedidos/confirmacion.html', {'pedido': pedido})

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Pedido

@login_required
def historial(request):
    pedidos = Pedido.objects.filter(usuario=request.user).order_by('-creado')
    return render(request, 'pedidos/historial.html', {'pedidos': pedidos})
