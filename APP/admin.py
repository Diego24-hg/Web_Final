# Configuración del panel /admin/ de Django.
# Aquí se decide qué modelos aparecen y cómo se listan.

from django.contrib import admin
from .models import Juego, Compra
# Permite administrar juegos desde el panel oficial de Django.
@admin.register(Juego)
# Configura columnas, búsqueda y filtros para juegos.
class JuegoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'precio', 'stock', 'genero', 'desarrollador', 'descuento')
    search_fields = ('nombre', 'genero', 'desarrollador')
    list_filter = ('genero', 'stock')
    
# Permite ver compras desde el panel oficial de Django.
@admin.register(Compra)
# Configura columnas, búsqueda y filtros para compras.
class CompraAdmin(admin.ModelAdmin):
    list_display = ('pedido_id', 'email', 'metodo', 'total', 'fecha')
    search_fields = ('pedido_id', 'email')
    list_filter = ('metodo', 'fecha')