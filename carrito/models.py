from django.db import models
from django.contrib.auth.models import User
from juegos.models import Juego

class Carrito(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='carrito')
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Carrito"
        verbose_name_plural = "Carritos"
    
    def __str__(self):
        return f"Carrito de {self.usuario.username}"
    
    @property
    def total_items(self):
        return self.items.count()
    
    @property
    def subtotal(self):
        return sum(item.total for item in self.items.all())
    
    @property
    def total(self):
        # Aquí puedes agregar lógica de impuestos o descuentos si es necesario
        return self.subtotal
    
    def limpiar(self):
        """Elimina todos los items del carrito"""
        self.items.all().delete()


class ItemCarrito(models.Model):
    carrito = models.ForeignKey(Carrito, on_delete=models.CASCADE, related_name='items')
    juego = models.ForeignKey(Juego, on_delete=models.CASCADE)
    agregado = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Item del Carrito"
        verbose_name_plural = "Items del Carrito"
        unique_together = ['carrito', 'juego']
        ordering = ['-agregado']
    
    def __str__(self):
        return f"{self.juego.nombre} en carrito de {self.carrito.usuario.username}"
    
    @property
    def precio_unitario(self):
        return self.juego.precio_final
    
    @property
    def total(self):
        # Los juegos digitales siempre cantidad = 1
        return self.precio_unitario
