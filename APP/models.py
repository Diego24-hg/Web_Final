"""Modelos de base de datos del proyecto.

Aquí se definen las tablas principales: Juego y Compra.
"""

# Importa las herramientas de modelos de Django.
from django.db import models
# Se usa User para relacionar compras con usuarios registrados.
from django.contrib.auth.models import User

# Tabla de juegos disponibles en la tienda.
class Juego(models.Model):
    nombre = models.CharField(max_length=100)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    ventas = models.PositiveIntegerField(default=0)
    genero = models.CharField(max_length=50)
    desarrollador = models.CharField(max_length=100, blank=True)
    plataformas = models.CharField(max_length=200, default='PC')
    imagen = models.URLField(max_length=500, blank=True)
    descuento = models.PositiveIntegerField(default=0)
    descripcion = models.TextField()
    video_url = models.URLField(max_length=500, blank=True, null=True)

    # Nombre que se mostrará en el admin de Django.
    # Texto que identifica la compra en el admin de Django.
    def __str__(self):
        return self.nombre

    # Convierte el texto de plataformas en una lista para usarlo en JavaScript.
    def plataformas_lista(self):
        return [p.strip() for p in self.plataformas.split(',') if p.strip()]

    # Convierte el juego a diccionario para enviarlo como JSON a la página.
    # Convierte la compra a JSON para mostrarla en perfil y admin.
    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "precio": float(self.precio),
            "stock": self.stock,
            "ventas": self.ventas,
            "genero": self.genero,
            "desarrollador": self.desarrollador,
            "plataformas": self.plataformas_lista(),
            "imagen": self.imagen or "https://images.unsplash.com/photo-1542751371-adc38448a05e?w=600&q=80",
            "descuento": self.descuento,
            "descripcion": self.descripcion,
            "videoUrl": self.video_url or "",
        }


# Tabla de compras realizadas por los usuarios.
class Compra(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='compras')
    pedido_id = models.CharField(max_length=50, unique=True)
    email = models.EmailField()
    metodo = models.CharField(max_length=50)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    iva = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    items = models.JSONField(default=list)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.pedido_id} - {self.email}'

    def to_dict(self):
        return {
            'id': self.pedido_id,
            'fecha': self.fecha.strftime('%d/%m/%Y %H:%M'),
            'email': self.email,
            'metodo': self.metodo,
            'subtotal': float(self.subtotal),
            'iva': float(self.iva),
            'total': f'{self.total:.2f}',
            'items': self.items,
        }