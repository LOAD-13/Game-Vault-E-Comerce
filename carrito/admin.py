from django.contrib import admin
from django.utils.html import format_html
from .models import Carrito, ItemCarrito


class ItemCarritoInline(admin.TabularInline):
    model = ItemCarrito
    extra = 0
    readonly_fields = ('agregado', 'precio_unitario', 'total')
    fields = ('juego', 'precio_unitario', 'total', 'agregado')
    can_delete = True
    
    def precio_unitario(self, obj):
        return f"${obj.precio_unitario}"
    precio_unitario.short_description = 'Precio'
    
    def total(self, obj):
        return f"${obj.total}"
    total.short_description = 'Total'


@admin.register(Carrito)
class CarritoAdmin(admin.ModelAdmin):
    list_display = (
        'usuario',
        'total_items_display',
        'subtotal_display',
        'creado',
        'actualizado'
    )
    search_fields = ('usuario__username', 'usuario__email')
    readonly_fields = ('creado', 'actualizado', 'total_items_display', 'subtotal_display', 'total_display')
    date_hierarchy = 'actualizado'
    list_per_page = 25
    
    inlines = [ItemCarritoInline]
    
    fieldsets = (
        ('Información del Carrito', {
            'fields': ('usuario',)
        }),
        ('Resumen', {
            'fields': ('total_items_display', 'subtotal_display', 'total_display')
        }),
        ('Fechas', {
            'fields': ('creado', 'actualizado'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['limpiar_carritos']
    
    def total_items_display(self, obj):
        return obj.total_items
    total_items_display.short_description = 'Items'
    
    def subtotal_display(self, obj):
        return f"${obj.subtotal}"
    subtotal_display.short_description = 'Subtotal'
    
    def total_display(self, obj):
        return format_html(
            '<strong style="color: #10b981; font-size: 16px;">${}</strong>',
            obj.total
        )
    total_display.short_description = 'Total'
    
    def limpiar_carritos(self, request, queryset):
        total_items = 0
        for carrito in queryset:
            total_items += carrito.items.count()
            carrito.limpiar()
        self.message_user(request, f'Se limpiaron {queryset.count()} carrito(s) ({total_items} items eliminados).')
    limpiar_carritos.short_description = '🗑️ Limpiar carritos seleccionados'
    
    def get_queryset(self, request):
        """Optimización"""
        qs = super().get_queryset(request)
        return qs.select_related('usuario').prefetch_related('items__juego')


@admin.register(ItemCarrito)
class ItemCarritoAdmin(admin.ModelAdmin):
    list_display = (
        'carrito_usuario',
        'juego',
        'ver_cover',
        'precio_display',
        'agregado'
    )
    list_filter = ('agregado',)
    search_fields = (
        'carrito__usuario__username',
        'juego__nombre'
    )
    date_hierarchy = 'agregado'
    readonly_fields = ('agregado', 'precio_display', 'total_display')
    list_per_page = 30
    
    def carrito_usuario(self, obj):
        return obj.carrito.usuario.username
    carrito_usuario.short_description = 'Usuario'
    
    def ver_cover(self, obj):
        if obj.juego.cover:
            return format_html(
                '<img src="{}" style="width: 30px; height: 40px; object-fit: cover; border-radius: 3px;" />',
                obj.juego.cover.url
            )
        return '-'
    ver_cover.short_description = 'Cover'
    
    def precio_display(self, obj):
        return f"${obj.precio_unitario}"
    precio_display.short_description = 'Precio'
    
    def total_display(self, obj):
        return f"${obj.total}"
    total_display.short_description = 'Total'
    
    def get_queryset(self, request):
        """Optimización"""
        qs = super().get_queryset(request)
        return qs.select_related('carrito__usuario', 'juego')
