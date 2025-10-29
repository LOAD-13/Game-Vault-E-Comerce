from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from .models import Perfil, Wishlist


class PerfilInline(admin.StackedInline):
    model = Perfil
    can_delete = False
    verbose_name = 'Perfil'
    verbose_name_plural = 'Perfil'
    fields = (
        'avatar',
        'bio',
        'fecha_nacimiento',
        'pais',
        ('recibir_newsletters', 'mostrar_biblioteca_publica')
    )


class UserAdmin(BaseUserAdmin):
    inlines = (PerfilInline,)
    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'is_staff',
        'is_active',
        'date_joined',
        'total_compras'
    )
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'date_joined')
    
    def total_compras(self, obj):
        return obj.perfil.total_juegos_comprados
    total_compras.short_description = 'Juegos Comprados'


# Re-registrar User con el admin personalizado
admin.site.unregister(User)
admin.site.register(User, UserAdmin)


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'ver_avatar',
        'pais',
        'fecha_nacimiento',
        'recibir_newsletters',
        'total_juegos',
        'creado'
    )
    list_filter = ('recibir_newsletters', 'mostrar_biblioteca_publica', 'pais', 'creado')
    search_fields = ('user__username', 'user__email', 'user__first_name', 'user__last_name')
    readonly_fields = ('creado', 'actualizado')
    date_hierarchy = 'creado'
    list_per_page = 25
    
    fieldsets = (
        ('Usuario', {
            'fields': ('user',)
        }),
        ('Información Personal', {
            'fields': ('avatar', 'bio', 'fecha_nacimiento', 'pais')
        }),
        ('Preferencias', {
            'fields': ('recibir_newsletters', 'mostrar_biblioteca_publica')
        }),
        ('Metadatos', {
            'fields': ('creado', 'actualizado'),
            'classes': ('collapse',)
        }),
    )
    
    def ver_avatar(self, obj):
        if obj.avatar:
            return format_html(
                '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 50%;" />',
                obj.avatar.url
            )
        return '👤'
    ver_avatar.short_description = 'Avatar'
    
    def total_juegos(self, obj):
        return obj.total_juegos_comprados
    total_juegos.short_description = 'Juegos Comprados'


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = (
        'usuario',
        'juego',
        'ver_cover',
        'notificar_descuento',
        'precio_actual',
        'agregado'
    )
    list_filter = ('notificar_descuento', 'agregado')
    search_fields = (
        'usuario__username',
        'usuario__email',
        'juego__nombre'
    )
    date_hierarchy = 'agregado'
    list_per_page = 30
    readonly_fields = ('agregado',)
    
    def ver_cover(self, obj):
        if obj.juego.cover:
            return format_html(
                '<img src="{}" style="width: 40px; height: 50px; object-fit: cover; border-radius: 3px;" />',
                obj.juego.cover.url
            )
        return '-'
    ver_cover.short_description = 'Cover'
    
    def precio_actual(self, obj):
        return f"${obj.juego.precio_final}"
    precio_actual.short_description = 'Precio'
    
    def get_queryset(self, request):
        """Optimización: pre-cargar relaciones"""
        qs = super().get_queryset(request)
        return qs.select_related('usuario', 'juego')
