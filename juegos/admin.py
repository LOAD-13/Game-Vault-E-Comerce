from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count, Avg
from .models import Plataforma, Genero, Desarrolladora, Juego, Screenshot, Requisitos


@admin.register(Plataforma)
class PlataformaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'slug', 'icono', 'total_juegos')
    search_fields = ('nombre',)
    prepopulated_fields = {'slug': ('nombre',)}
    
    def total_juegos(self, obj):
        return obj.juegos.count()
    total_juegos.short_description = 'Total de Juegos'


@admin.register(Genero)
class GeneroAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'slug', 'total_juegos')
    search_fields = ('nombre',)
    prepopulated_fields = {'slug': ('nombre',)}
    list_per_page = 20
    
    def total_juegos(self, obj):
        return obj.juegos.count()
    total_juegos.short_description = 'Total de Juegos'


@admin.register(Desarrolladora)
class DesarrolladoraAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'slug', 'sitio_web', 'ver_logo', 'total_juegos')
    search_fields = ('nombre',)
    prepopulated_fields = {'slug': ('nombre',)}
    list_per_page = 20
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'slug', 'descripcion')
        }),
        ('Multimedia y Enlaces', {
            'fields': ('logo', 'sitio_web')
        }),
    )
    
    def ver_logo(self, obj):
        if obj.logo:
            return format_html(
                '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 5px;" />',
                obj.logo.url
            )
        return '-'
    ver_logo.short_description = 'Logo'
    
    def total_juegos(self, obj):
        return obj.juegos.count()
    total_juegos.short_description = 'Total de Juegos'


class ScreenshotInline(admin.TabularInline):
    model = Screenshot
    extra = 1
    fields = ('imagen', 'orden', 'preview')
    readonly_fields = ('preview',)
    
    def preview(self, obj):
        if obj.imagen:
            return format_html(
                '<img src="{}" style="max-width: 150px; max-height: 100px; border-radius: 5px;" />',
                obj.imagen.url
            )
        return '-'
    preview.short_description = 'Vista Previa'


class RequisitosInline(admin.StackedInline):
    model = Requisitos
    extra = 0
    fields = (
        ('plataforma', 'tipo'),
        'sistema_operativo',
        'procesador',
        'memoria',
        'graficos',
        'almacenamiento',
        'notas_adicionales'
    )


@admin.register(Juego)
class JuegoAdmin(admin.ModelAdmin):
    list_display = (
        'nombre',
        'ver_cover',
        'desarrolladora',
        'precio_display',
        'precio_descuento_display',
        'disponible',
        'destacado',
        'rating_display',
        'fecha_lanzamiento'
    )
    list_filter = (
        'disponible',
        'destacado',
        'clasificacion',
        'generos',
        'plataformas',
        'fecha_lanzamiento'
    )
    search_fields = ('nombre__icontains', 'descripcion__icontains', 'desarrolladora__nombre')
    prepopulated_fields = {'slug': ('nombre',)}
    filter_horizontal = ('plataformas', 'generos')
    date_hierarchy = 'fecha_lanzamiento'
    list_per_page = 25
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'slug', 'desarrolladora', 'descripcion_corta', 'descripcion')
        }),
        ('Categorización', {
            'fields': ('generos', 'plataformas', 'clasificacion')
        }),
        ('Precios y Disponibilidad', {
            'fields': ('precio', 'precio_descuento', 'disponible', 'destacado'),
            'classes': ('collapse',)
        }),
        ('Multimedia', {
            'fields': ('cover', 'trailer_url'),
            'classes': ('collapse',)
        }),
        ('Fechas', {
            'fields': ('fecha_lanzamiento',),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [ScreenshotInline, RequisitosInline]
    
    actions = ['marcar_disponible', 'marcar_no_disponible', 'marcar_destacado', 'quitar_destacado']
    
    def ver_cover(self, obj):
        if obj.cover:
            return format_html(
                '<img src="{}" style="width: 60px; height: 80px; object-fit: cover; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.3);" />',
                obj.cover.url
            )
        return '-'
    ver_cover.short_description = 'Cover'
    
    def precio_display(self, obj):
        return f"${obj.precio}"
    precio_display.short_description = 'Precio'
    precio_display.admin_order_field = 'precio'
    
    def precio_descuento_display(self, obj):
        if obj.precio_descuento:
            porcentaje = obj.porcentaje_descuento
            return format_html(
                '<span style="color: #10b981; font-weight: bold;">${} (-{}%)</span>',
                obj.precio_descuento,
                porcentaje
            )
        return '-'
    precio_descuento_display.short_description = 'Descuento'
    
    def rating_display(self, obj):
        rating = obj.rating_promedio
        if rating:
            stars = '★' * int(rating) + '☆' * (5 - int(rating))
            return format_html(
                '<span style="color: #fbbf24; font-size: 14px;" title="{}">{}</span>',
                f'{rating:.1f}',
                stars
            )
        return '-'
    rating_display.short_description = 'Rating'


    
    def marcar_disponible(self, request, queryset):
        updated = queryset.update(disponible=True)
        self.message_user(request, f'{updated} juego(s) marcado(s) como disponible.')
    marcar_disponible.short_description = '✅ Marcar como disponible'
    
    def marcar_no_disponible(self, request, queryset):
        updated = queryset.update(disponible=False)
        self.message_user(request, f'{updated} juego(s) marcado(s) como no disponible.')
    marcar_no_disponible.short_description = '❌ Marcar como no disponible'
    
    def marcar_destacado(self, request, queryset):
        updated = queryset.update(destacado=True)
        self.message_user(request, f'{updated} juego(s) marcado(s) como destacado.')
    marcar_destacado.short_description = '⭐ Marcar como destacado'
    
    def quitar_destacado(self, request, queryset):
        updated = queryset.update(destacado=False)
        self.message_user(request, f'{updated} juego(s) sin destacar.')
    quitar_destacado.short_description = '⭕ Quitar destacado'
    
    def get_queryset(self, request):
        """Optimización: pre-cargar relaciones para evitar N+1 queries"""
        qs = super().get_queryset(request)
        return qs.select_related('desarrolladora').prefetch_related('generos', 'plataformas')


@admin.register(Screenshot)
class ScreenshotAdmin(admin.ModelAdmin):
    list_display = ('juego', 'orden', 'preview_thumbnail')
    list_filter = ('juego',)
    search_fields = ('juego__nombre',)
    list_per_page = 30
    
    def preview_thumbnail(self, obj):
        if obj.imagen:
            return format_html(
                '<img src="{}" style="max-width: 200px; max-height: 100px; border-radius: 5px;" />',
                obj.imagen.url
            )
        return '-'
    preview_thumbnail.short_description = 'Vista Previa'


@admin.register(Requisitos)
class RequisitosAdmin(admin.ModelAdmin):
    list_display = ('juego', 'plataforma', 'tipo', 'sistema_operativo', 'procesador')
    list_filter = ('tipo', 'plataforma')
    search_fields = ('juego__nombre', 'sistema_operativo')
    list_per_page = 30
