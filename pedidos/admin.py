from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import Pedido, ItemPedido, CodigoActivacion


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0
    readonly_fields = ('juego', 'precio', 'total_display', 'codigo_link')
    fields = ('juego', 'precio', 'total_display', 'codigo_link')
    can_delete = False
    
    def total_display(self, obj):
        return f"${obj.total}"
    total_display.short_description = 'Total'
    
    def codigo_link(self, obj):
        if obj.codigo_activacion:
            url = reverse('admin:pedidos_codigoactivacion_change', args=[obj.codigo_activacion.pk])
            return format_html(
                '<a href="{}" style="color: #10b981; font-weight: bold;">{}</a>',
                url,
                obj.codigo_activacion.codigo
            )
        return format_html('<span style="color: #ef4444;">Sin asignar</span>')
    codigo_link.short_description = 'Código'


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = (
        'numero_pedido_display',
        'usuario',
        'estado_display',
        'total_display',
        'total_items',
        'creado',
        'pagado_en'
    )
    list_filter = ('estado', 'creado', 'pagado_en')
    search_fields = (
        'id',
        'usuario__username',
        'usuario__email',
        'stripe_session_id',
        'stripe_payment_intent'
    )
    readonly_fields = (
        'numero_pedido_display',
        'creado',
        'actualizado',
        'pagado_en',
        'subtotal',
        'total',
        'stripe_session_id',
        'stripe_payment_intent'
    )
    date_hierarchy = 'creado'
    list_per_page = 25
    
    fieldsets = (
        ('Información del Pedido', {
            'fields': ('numero_pedido_display', 'usuario', 'estado')
        }),
        ('Montos', {
            'fields': ('subtotal', 'total')
        }),
        ('Información de Stripe', {
            'fields': ('stripe_session_id', 'stripe_payment_intent'),
            'classes': ('collapse',)
        }),
        ('Fechas', {
            'fields': ('creado', 'pagado_en', 'actualizado'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [ItemPedidoInline]
    
    actions = ['marcar_como_pagado', 'exportar_codigos']
    
    def numero_pedido_display(self, obj):
        return obj.numero_pedido
    numero_pedido_display.short_description = 'N° Pedido'
    
    def estado_display(self, obj):
        colores = {
            'pendiente': '#f59e0b',
            'pagado': '#10b981',
            'fallido': '#ef4444',
            'reembolsado': '#6b7280'
        }
        color = colores.get(obj.estado, '#6b7280')
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold; font-size: 11px;">{}</span>',
            color,
            obj.get_estado_display().upper()
        )
    estado_display.short_description = 'Estado'
    
    def total_display(self, obj):
        return format_html(
            '<strong style="color: #10b981; font-size: 14px;">${}</strong>',
            obj.total
        )
    total_display.short_description = 'Total'
    total_display.admin_order_field = 'total'
    
    def total_items(self, obj):
        return obj.items.count()
    total_items.short_description = 'Items'
    
    def marcar_como_pagado(self, request, queryset):
        pedidos_actualizados = 0
        for pedido in queryset.filter(estado='pendiente'):
            pedido.marcar_como_pagado()
            pedidos_actualizados += 1
        
        self.message_user(
            request,
            f'{pedidos_actualizados} pedido(s) marcado(s) como pagado y códigos asignados.'
        )
    marcar_como_pagado.short_description = '✅ Marcar como pagado y asignar códigos'
    
    def exportar_codigos(self, request, queryset):
        # Esta acción la implementaremos más adelante con un CSV
        self.message_user(request, 'Función de exportación en desarrollo.')
    exportar_codigos.short_description = '📥 Exportar códigos de activación'
    
    def get_queryset(self, request):
        """Optimización"""
        qs = super().get_queryset(request)
        return qs.select_related('usuario').prefetch_related('items__juego', 'items__codigo_activacion')


@admin.register(ItemPedido)
class ItemPedidoAdmin(admin.ModelAdmin):
    list_display = (
        'pedido_numero',
        'usuario_pedido',
        'juego',
        'precio',
        'codigo_estado'
    )
    list_filter = ('pedido__estado', 'pedido__creado')
    search_fields = (
        'pedido__id',
        'pedido__usuario__username',
        'juego__nombre',
        'codigo_activacion__codigo'
    )
    readonly_fields = ('pedido', 'juego', 'precio', 'total_display')
    list_per_page = 30
    
    def pedido_numero(self, obj):
        return obj.pedido.numero_pedido
    pedido_numero.short_description = 'N° Pedido'
    
    def usuario_pedido(self, obj):
        return obj.pedido.usuario.username
    usuario_pedido.short_description = 'Usuario'
    
    def codigo_estado(self, obj):
        if obj.codigo_activacion:
            return format_html(
                '<span style="color: #10b981;">✓ {}</span>',
                obj.codigo_activacion.codigo
            )
        return format_html('<span style="color: #ef4444;">✗ Sin asignar</span>')
    codigo_estado.short_description = 'Código'
    
    def total_display(self, obj):
        return f"${obj.total}"
    total_display.short_description = 'Total'
    
    def get_queryset(self, request):
        """Optimización"""
        qs = super().get_queryset(request)
        return qs.select_related('pedido__usuario', 'juego', 'codigo_activacion')


@admin.register(CodigoActivacion)
class CodigoActivacionAdmin(admin.ModelAdmin):
    list_display = (
        'codigo',
        'juego',
        'plataforma',
        'estado_display',
        'usado_por',
        'creado',
        'usado_en'
    )
    list_filter = ('usado', 'revocado', 'plataforma', 'creado')
    search_fields = (
        'codigo__exact',
        'juego__nombre',
        'item_pedido__pedido__usuario__username'
    )
    readonly_fields = ('codigo', 'creado', 'usado_en', 'usado_por')
    date_hierarchy = 'creado'
    list_per_page = 30
    
    fieldsets = (
        ('Información del Código', {
            'fields': ('codigo', 'juego', 'plataforma')
        }),
        ('Estado', {
            'fields': ('usado', 'revocado', 'usado_por', 'usado_en')
        }),
        ('Notas', {
            'fields': ('notas',),
            'classes': ('collapse',)
        }),
        ('Fechas', {
            'fields': ('creado',),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['generar_codigos_masivos', 'revocar_codigos', 'activar_codigos']
    
    def estado_display(self, obj):
        if obj.revocado:
            return format_html(
                '<span style="background: #ef4444; color: white; padding: 3px 10px; border-radius: 10px; font-size: 10px;">REVOCADO</span>'
            )
        elif obj.usado:
            return format_html(
                '<span style="background: #6b7280; color: white; padding: 3px 10px; border-radius: 10px; font-size: 10px;">USADO</span>'
            )
        else:
            return format_html(
                '<span style="background: #10b981; color: white; padding: 3px 10px; border-radius: 10px; font-size: 10px;">DISPONIBLE</span>'
            )
    estado_display.short_description = 'Estado'
    
    def usado_por(self, obj):
        if obj.usado and hasattr(obj, 'item_pedido'):
            return obj.item_pedido.pedido.usuario.username
        return '-'
    usado_por.short_description = 'Usado por'
    
    def generar_codigos_masivos(self, request, queryset):
        # Implementaremos esto en la siguiente fase con un formulario
        self.message_user(request, 'Función de generación masiva en desarrollo.')
    generar_codigos_masivos.short_description = '🔑 Generar códigos masivos'
    
    def revocar_codigos(self, request, queryset):
        updated = queryset.filter(usado=False).update(revocado=True)
        self.message_user(request, f'{updated} código(s) revocado(s).')
    revocar_codigos.short_description = '🚫 Revocar códigos'
    
    def activar_codigos(self, request, queryset):
        updated = queryset.update(revocado=False)
        self.message_user(request, f'{updated} código(s) activado(s).')
    activar_codigos.short_description = '✅ Activar códigos'
    
    def get_queryset(self, request):
        """Optimización"""
        qs = super().get_queryset(request)
        return qs.select_related('juego', 'plataforma').prefetch_related('item_pedido__pedido__usuario')
