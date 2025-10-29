from django.db import models
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse

class Plataforma(models.Model):
    nombre = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=50, unique=True, blank=True)
    icono = models.CharField(max_length=50, blank=True, help_text="Clase de ícono (ej: fa-windows)")
    
    class Meta:
        verbose_name_plural = "Plataformas"
        ordering = ['nombre']
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.nombre


class Genero(models.Model):
    nombre = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=50, unique=True, blank=True)
    descripcion = models.TextField(blank=True)
    
    class Meta:
        verbose_name = "Género"
        verbose_name_plural = "Géneros"
        ordering = ['nombre']
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.nombre


class Desarrolladora(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    logo = models.ImageField(upload_to='desarrolladoras/', blank=True, null=True)
    sitio_web = models.URLField(blank=True)
    descripcion = models.TextField(blank=True)
    
    class Meta:
        verbose_name_plural = "Desarrolladoras"
        ordering = ['nombre']
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.nombre


class Juego(models.Model):
    # Información básica
    nombre = models.CharField(max_length=200, db_index=True)
    slug = models.SlugField(max_length=200, unique=True, blank=True, db_index=True)
    descripcion = models.TextField()
    descripcion_corta = models.CharField(max_length=300, help_text="Descripción breve para cards")
    
    # Relaciones
    desarrolladora = models.ForeignKey(Desarrolladora, on_delete=models.CASCADE, related_name='juegos')
    plataformas = models.ManyToManyField(Plataforma, related_name='juegos')
    generos = models.ManyToManyField(Genero, related_name='juegos')
    
    # Multimedia
    cover = models.ImageField(upload_to='juegos/covers/', help_text="Imagen principal del juego")
    trailer_url = models.URLField(blank=True, help_text="URL de YouTube")
    
    # Precios y disponibilidad
    precio = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    precio_descuento = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    disponible = models.BooleanField(default=True, db_index=True)
    
    # Metadata
    fecha_lanzamiento = models.DateField()
    destacado = models.BooleanField(default=False, db_index=True, help_text="Mostrar en home")
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)
    
    # Clasificación de edad
    CLASIFICACIONES = [
        ('E', 'Everyone'),
        ('E10+', 'Everyone 10+'),
        ('T', 'Teen'),
        ('M', 'Mature 17+'),
        ('AO', 'Adults Only 18+'),
    ]
    clasificacion = models.CharField(max_length=4, choices=CLASIFICACIONES, default='E')
    
    class Meta:
        verbose_name = "Juego"
        ordering = ['-creado']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['disponible', 'destacado']),
        ]
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.nombre
    
    def get_absolute_url(self):
        return reverse('juegos:detalle', kwargs={'slug': self.slug})
    
    @property
    def precio_final(self):
        """Retorna el precio con descuento si existe, sino el precio normal"""
        return self.precio_descuento if self.precio_descuento else self.precio
    
    @property
    def tiene_descuento(self):
        return self.precio_descuento is not None and self.precio_descuento < self.precio
    
    @property
    def porcentaje_descuento(self):
        if self.tiene_descuento:
            descuento = ((self.precio - self.precio_descuento) / self.precio) * 100
            return int(descuento)
        return 0
    
    @property
    def rating_promedio(self):
        """Calcula el promedio de ratings de reviews aprobadas"""
        reviews = self.reviews.filter(aprobado=True)
        if reviews.exists():
            return reviews.aggregate(models.Avg('rating'))['rating__avg']
        return 0


class Screenshot(models.Model):
    juego = models.ForeignKey(Juego, on_delete=models.CASCADE, related_name='screenshots')
    imagen = models.ImageField(upload_to='juegos/screenshots/')
    orden = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['orden']
    
    def __str__(self):
        return f"Screenshot {self.orden} - {self.juego.nombre}"


class Requisitos(models.Model):
    TIPOS = [
        ('minimos', 'Mínimos'),
        ('recomendados', 'Recomendados'),
    ]
    
    juego = models.ForeignKey(Juego, on_delete=models.CASCADE, related_name='requisitos')
    plataforma = models.ForeignKey(Plataforma, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=20, choices=TIPOS)
    
    sistema_operativo = models.CharField(max_length=100)
    procesador = models.CharField(max_length=150)
    memoria = models.CharField(max_length=50)
    graficos = models.CharField(max_length=150)
    almacenamiento = models.CharField(max_length=50)
    notas_adicionales = models.TextField(blank=True)
    
    class Meta:
        verbose_name = "Requisito"
        verbose_name_plural = "Requisitos"
        unique_together = ['juego', 'plataforma', 'tipo']
    
    def __str__(self):
        return f"{self.juego.nombre} - {self.plataforma.nombre} ({self.get_tipo_display()})"
