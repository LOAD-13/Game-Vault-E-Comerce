from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from juegos.models import Juego

class Review(models.Model):
    # Relaciones
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    juego = models.ForeignKey(Juego, on_delete=models.CASCADE, related_name='reviews')
    
    # Contenido
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Calificación de 1 a 5 estrellas"
    )
    titulo = models.CharField(max_length=200)
    contenido = models.TextField()
    
    # Estado
    aprobado = models.BooleanField(default=False, db_index=True)
    compra_verificada = models.BooleanField(default=False)
    
    # Votos (útil/no útil)
    votos_positivos = models.PositiveIntegerField(default=0)
    votos_negativos = models.PositiveIntegerField(default=0)
    
    # Timestamps
    creado = models.DateTimeField(auto_now_add=True, db_index=True)
    actualizado = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Review"
        verbose_name_plural = "Reviews"
        unique_together = ['usuario', 'juego']  # Un usuario solo puede hacer una review por juego
        ordering = ['-creado']
    
    def __str__(self):
        return f"Review de {self.usuario.username} para {self.juego.nombre}"
    
    @property
    def total_votos(self):
        return self.votos_positivos + self.votos_negativos
    
    @property
    def porcentaje_utilidad(self):
        if self.total_votos > 0:
            return int((self.votos_positivos / self.total_votos) * 100)
        return 0
    
    def verificar_compra(self):
        """Verifica si el usuario compró el juego"""
        from pedidos.models import Pedido
        ha_comprado = Pedido.objects.filter(
            usuario=self.usuario,
            estado='pagado',
            items__juego=self.juego
        ).exists()
        self.compra_verificada = ha_comprado
        self.save()
        return ha_comprado


class VotoReview(models.Model):
    TIPOS = [
        ('positivo', 'Útil'),
        ('negativo', 'No útil'),
    ]
    
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='votos')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=10, choices=TIPOS)
    creado = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Voto de Review"
        verbose_name_plural = "Votos de Reviews"
        unique_together = ['review', 'usuario']
    
    def __str__(self):
        return f"{self.usuario.username} votó '{self.get_tipo_display()}' en review de {self.review.juego.nombre}"
    
    def save(self, *args, **kwargs):
        # Actualizar contadores de la review
        super().save(*args, **kwargs)
        self.review.votos_positivos = self.review.votos.filter(tipo='positivo').count()
        self.review.votos_negativos = self.review.votos.filter(tipo='negativo').count()
        self.review.save()
