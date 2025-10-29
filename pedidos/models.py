from django.db import models
from django.contrib.auth.models import User
from juegos.models import Juego
import secrets
import string

class Pedido(models.Model):
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('pagado', 'Pagado'),
        ('fallido', 'Fallido'),
        ('reembolsado', 'Reembolsado'),
    ]
    
    # Información del pedido
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pedidos')
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente', db_index=True)
    
    # Precios
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Información de Stripe
    stripe_session_id = models.CharField(max_length=200, unique=True, blank=True, null=True)
    stripe_payment_intent = models.CharField(max_length=200, blank=True)
    
    # Timestamps
    creado = models.DateTimeField(auto_now_add=True, db_index=True)
    pagado_en = models.DateTimeField(null=True, blank=True)
    actualizado = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"
        ordering = ['-creado']
    
    def __str__(self):
        return f"Pedido #{self.id} - {self.usuario.username} - {self.get_estado_display()}"
    
    @property
    def numero_pedido(self):
        return f"GV-{self.id:06d}"
    
    def marcar_como_pagado(self):
        """Marca el pedido como pagado y asigna códigos de activación"""
        from django.utils import timezone
        self.estado = 'pagado'
        self.pagado_en = timezone.now()
        self.save()
        
        # Asignar códigos de activación a cada item
        for item in self.items.all():
            item.asignar_codigo()


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='items')
    juego = models.ForeignKey(Juego, on_delete=models.CASCADE)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    codigo_activacion = models.OneToOneField(
        'CodigoActivacion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='item_pedido'
    )
    
    class Meta:
        verbose_name = "Item del Pedido"
        verbose_name_plural = "Items del Pedido"
    
    def __str__(self):
        return f"{self.juego.nombre} - Pedido #{self.pedido.id}"
    
    @property
    def total(self):
        return self.precio
    
    def asignar_codigo(self):
        """Asigna un código de activación disponible a este item"""
        if not self.codigo_activacion:
            codigo_disponible = CodigoActivacion.objects.filter(
                juego=self.juego,
                usado=False,
                revocado=False
            ).first()
            
            if codigo_disponible:
                codigo_disponible.usado = True
                codigo_disponible.save()
                self.codigo_activacion = codigo_disponible
                self.save()
                return True
        return False


class CodigoActivacion(models.Model):
    juego = models.ForeignKey(Juego, on_delete=models.CASCADE, related_name='codigos')
    codigo = models.CharField(max_length=25, unique=True, db_index=True)
    plataforma = models.ForeignKey('juegos.Plataforma', on_delete=models.CASCADE)
    
    usado = models.BooleanField(default=False, db_index=True)
    revocado = models.BooleanField(default=False)
    
    creado = models.DateTimeField(auto_now_add=True)
    usado_en = models.DateTimeField(null=True, blank=True)
    
    notas = models.TextField(blank=True, help_text="Notas internas sobre este código")
    
    class Meta:
        verbose_name = "Código de Activación"
        verbose_name_plural = "Códigos de Activación"
        ordering = ['-creado']
    
    def __str__(self):
        estado = "Usado" if self.usado else "Revocado" if self.revocado else "Disponible"
        return f"{self.codigo} - {self.juego.nombre} ({estado})"
    
    @staticmethod
    def generar_codigo(longitud=20):
        """Genera un código aleatorio alfanumérico"""
        caracteres = string.ascii_uppercase + string.digits
        # Formato: XXXXX-XXXXX-XXXXX-XXXXX
        partes = []
        for _ in range(4):
            parte = ''.join(secrets.choice(caracteres) for _ in range(5))
            partes.append(parte)
        return '-'.join(partes)
    
    def save(self, *args, **kwargs):
        if not self.codigo:
            self.codigo = self.generar_codigo()
        super().save(*args, **kwargs)
