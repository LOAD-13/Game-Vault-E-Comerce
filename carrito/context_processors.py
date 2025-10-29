from .models import Carrito

def carrito_context(request):
    carrito = None
    total_items = 0
    subtotal = 0
    
    if request.user.is_authenticated:
        carrito, _ = Carrito.objects.get_or_create(usuario=request.user)
        total_items = carrito.total_items
        subtotal = carrito.subtotal
    
    return {
        'carrito': carrito,
        'carrito_total_items': total_items,
        'carrito_subtotal': subtotal,
    }
