from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Perfil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    avatar = models.ImageField(upload_to='avatares/', blank=True, null=True)
    bio = models.TextField(max_length=500, blank=True)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    pais = models.CharField(max_length=50, blank=True)
    
    # Preferencias
    recibir_newsletters = models.BooleanField(default=True)
    mostrar_biblioteca_publica = models.BooleanField(default=False)
    
    # Metadata
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Perfil"
        verbose_name_plural = "Perfiles"
    
    def __str__(self):
        return f"Perfil de {self.user.username}"
    
    @property
    def total_juegos_comprados(self):
        from pedidos.models import Pedido
        return Pedido.objects.filter(
            usuario=self.user,
            estado='pagado'
        ).aggregate(
            total=models.Count('items__juego', distinct=True)
        )['total'] or 0


# Signal para crear perfil automáticamente al crear usuario
@receiver(post_save, sender=User)
def crear_perfil_usuario(sender, instance, created, **kwargs):
    if created:
        Perfil.objects.create(user=instance)


@receiver(post_save, sender=User)
def guardar_perfil_usuario(sender, instance, **kwargs):
    instance.perfil.save()


class Wishlist(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist')
    juego = models.ForeignKey('juegos.Juego', on_delete=models.CASCADE, related_name='en_wishlists')
    agregado = models.DateTimeField(auto_now_add=True)
    notificar_descuento = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Wishlist"
        verbose_name_plural = "Wishlists"
        unique_together = ['usuario', 'juego']
        ordering = ['-agregado']
    
    def __str__(self):
        return f"{self.usuario.username} - {self.juego.nombre}"
