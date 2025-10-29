from django.contrib import admin
from django.utils.html import format_html
from .models import Review, VotoReview


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        'usuario',
        'juego',
        'rating_display',
        'titulo',
        'aprobado_display',
        'compra_verificada_display',
        'utilidad_display',
        'creado'
    )
    list_filter = (
        'aprobado',
        'compra_verificada',
        'rating',
        'creado'
    )
    search_fields = (
        'usuario__username',
        'juego__nombre',
        'titulo',
        'contenido'
    )
    readonly_fields = (
        'usuario',
        'juego',
        'creado',
        'actualizado',
        'votos_positivos',
        'votos_negativos',
        'utilidad_display'
    )
    date_hierarchy = 'creado'
    list_per_page = 25
    
    fieldsets = (
        ('Información de la Review', {
            'fields': ('usuario', 'juego', 'rating', 'titulo', 'contenido')
        }),
        ('Estado', {
            'fields': ('aprobado', 'compra_verificada')
        }),
        ('Votos', {
            'fields': ('votos_positivos', 'votos_negativos', 'utilidad_display'),
            'classes': ('collapse',)
        }),
        ('Fechas', {
            'fields': ('creado', 'actualizado'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['aprobar_reviews', 'rechazar_reviews', 'verificar_compras']
    
    def rating_display(self, obj):
        stars = '★' * obj.rating + '☆' * (5 - obj.rating)
        return format_html(
            '<span style="color: #fbbf24; font-size: 16px;">{}</span>',
            stars
        )
    rating_display.short_description = 'Rating'
    
    def aprobado_display(self, obj):
        if obj.aprobado:
            return format_html(
                '<span style="color: #10b981; font-weight: bold;">✓ Aprobado</span>'
            )
        return format_html(
            '<span style="color: #f59e0b; font-weight: bold;">⏳ Pendiente</span>'
        )
    aprobado_display.short_description = 'Estado'
    
    def compra_verificada_display(self, obj):
        if obj.compra_verificada:
            return format_html(
                '<span style="background: #10b981; color: white; padding: 2px 8px; border-radius: 8px; font-size: 10px;">✓ VERIFICADA</span>'
            )
        return '-'
    compra_verificada_display.short_description = 'Compra'
    
    def utilidad_display(self, obj):
        porcentaje = obj.porcentaje_utilidad
        total = obj.total_votos
        if total > 0:
            return format_html(
                '<div style="display: flex; align-items: center; gap: 8px;">'
                '<div style="width: 100px; height: 8px; background: #e5e7eb; border-radius: 4px; overflow: hidden;">'
                '<div style="width: {}%; height: 100%; background: #10b981;"></div>'
                '</div>'
                '<span style="font-size: 12px; color: #6b7280;">{}% ({}/{})</span>'
                '</div>',
                porcentaje,
                porcentaje,
                obj.votos_positivos,
                total
            )
        return '-'
    utilidad_display.short_description = 'Utilidad'
    
    def aprobar_reviews(self, request, queryset):
        updated = queryset.update(aprobado=True)
        self.message_user(request, f'{updated} review(s) aprobada(s).')
    aprobar_reviews.short_description = '✅ Aprobar reviews'
    
    def rechazar_reviews(self, request, queryset):
        updated = queryset.update(aprobado=False)
        self.message_user(request, f'{updated} review(s) rechazada(s).')
    rechazar_reviews.short_description = '❌ Rechazar reviews'
    
    def verificar_compras(self, request, queryset):
        verificadas = 0
        for review in queryset:
            if review.verificar_compra():
                verificadas += 1
        self.message_user(request, f'{verificadas} compra(s) verificada(s).')
    verificar_compras.short_description = '🔍 Verificar compras'
    
    def get_queryset(self, request):
        """Optimización"""
        qs = super().get_queryset(request)
        return qs.select_related('usuario', 'juego')


@admin.register(VotoReview)
class VotoReviewAdmin(admin.ModelAdmin):
    list_display = (
        'usuario',
        'review_info',
        'tipo_display',
        'creado'
    )
    list_filter = ('tipo', 'creado')
    search_fields = (
        'usuario__username',
        'review__juego__nombre'
    )
    readonly_fields = ('review', 'usuario', 'tipo', 'creado')
    date_hierarchy = 'creado'
    list_per_page = 30
    
    def review_info(self, obj):
        return f"{obj.review.usuario.username} - {obj.review.juego.nombre}"
    review_info.short_description = 'Review'
    
    def tipo_display(self, obj):
        if obj.tipo == 'positivo':
            return format_html(
                '<span style="color: #10b981; font-weight: bold;">👍 Útil</span>'
            )
        return format_html(
            '<span style="color: #ef4444; font-weight: bold;">👎 No útil</span>'
        )
    tipo_display.short_description = 'Voto'
    
    def get_queryset(self, request):
        """Optimización"""
        qs = super().get_queryset(request)
        return qs.select_related('usuario', 'review__usuario', 'review__juego')
