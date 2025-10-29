from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q, Count, Avg, F  # ← Agrega F aquí
from .models import Juego, Genero, Plataforma


def home(request):
    # Juegos destacados (sin ordenar por porcentaje_descuento)
    juegos_destacados = Juego.objects.filter(
        disponible=True, 
        destacado=True
    ).select_related('desarrolladora').prefetch_related('plataformas', 'generos')[:8]
    
    # Últimos lanzamientos
    ultimos_lanzamientos = Juego.objects.filter(
        disponible=True
    ).order_by('-fecha_lanzamiento').select_related('desarrolladora').prefetch_related('plataformas', 'generos')[:8]
    
    # Ofertas (juegos con precio_descuento)
    ofertas = Juego.objects.filter(
        disponible=True,
        precio_descuento__isnull=False,
        precio_descuento__lt=F('precio')  # ← Usa F() no models.F()
    ).select_related('desarrolladora').prefetch_related('plataformas', 'generos')[:8]
    
    context = {
        'juegos_destacados': juegos_destacados,
        'ultimos_lanzamientos': ultimos_lanzamientos,
        'ofertas': ofertas,
    }
    
    return render(request, 'juegos/home.html', context)



def catalogo(request):
    """Vista del catálogo de juegos con filtros"""
    juegos = Juego.objects.filter(disponible=True).select_related(
        'desarrolladora'
    ).prefetch_related('generos', 'plataformas')
    
    # Búsqueda
    query = request.GET.get('q', '')
    if query:
        juegos = juegos.filter(
            Q(nombre__icontains=query) |
            Q(descripcion__icontains=query) |
            Q(desarrolladora__nombre__icontains=query)
        )
    
    # Filtro por género
    genero_slug = request.GET.get('genero', '')
    if genero_slug:
        juegos = juegos.filter(generos__slug=genero_slug)
    
    # Filtro por plataforma
    plataforma_slug = request.GET.get('plataforma', '')
    if plataforma_slug:
        juegos = juegos.filter(plataformas__slug=plataforma_slug)
    
    # Filtro por precio
    precio_max = request.GET.get('precio_max', '')
    if precio_max:
        try:
            juegos = juegos.filter(precio__lte=float(precio_max))
        except ValueError:
            pass
    
    # Ordenamiento
    orden = request.GET.get('orden', '-fecha_lanzamiento')
    if orden == 'precio_asc':
        juegos = juegos.order_by('precio')
    elif orden == 'precio_desc':
        juegos = juegos.order_by('-precio')
    elif orden == 'nombre':
        juegos = juegos.order_by('nombre')
    elif orden == 'rating':
        juegos = juegos.annotate(avg_rating=Avg('reviews__rating')).order_by('-avg_rating')
    else:
        juegos = juegos.order_by(orden)
    
    # Paginación
    paginator = Paginator(juegos.distinct(), 24)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Data para filtros
    generos = Genero.objects.all()
    plataformas = Plataforma.objects.all()
    
    context = {
        'page_obj': page_obj,
        'generos': generos,
        'plataformas': plataformas,
        'query': query,
        'genero_slug': genero_slug,
        'plataforma_slug': plataforma_slug,
        'precio_max': precio_max,
        'orden': orden,
        'total_juegos': paginator.count,
    }
    
    return render(request, 'juegos/catalogo.html', context)


def detalle(request, slug):
    """Vista de detalle de un juego"""
    juego = get_object_or_404(
        Juego.objects.select_related('desarrolladora').prefetch_related(
            'generos', 'plataformas', 'screenshots', 'requisitos', 
            'reviews__usuario'
        ),
        slug=slug
    )
    
    # Reviews aprobadas
    reviews = juego.reviews.filter(aprobado=True).order_by('-creado')[:10]
    
    # Juegos relacionados (mismo género)
    juegos_relacionados = Juego.objects.filter(
        generos__in=juego.generos.all(),
        disponible=True
    ).exclude(id=juego.id).distinct()[:6]
    
    # Verificar si el usuario ya compró el juego
    usuario_compro = False
    if request.user.is_authenticated:
        from pedidos.models import Pedido
        usuario_compro = Pedido.objects.filter(
            usuario=request.user,
            estado='pagado',
            items__juego=juego
        ).exists()
    
    context = {
        'juego': juego,
        'reviews': reviews,
        'juegos_relacionados': juegos_relacionados,
        'usuario_compro': usuario_compro,
    }
    
    return render(request, 'juegos/detalle.html', context)
