"""
Rutas principales del proyecto GameKeys.

Cada path conecta una URL del navegador o una API con una función de views.py.
"""
from django.contrib import admin
from django.urls import path
from APP import views

urlpatterns = [
    # Panel oficial de Django para administrar usuarios, juegos y compras.
    path('admin/', admin.site.urls),

    # APIs que usa JavaScript para cargar datos y manejar usuarios.
    path('api/datos/', views.api_datos, name='api_datos'),
    path('api/usuarios/registro/', views.registrar_usuario),
    path('api/usuarios/login/', views.login_usuario),

    # Páginas visibles del sitio web.
    path('', views.index, name='index'),
    path('index.html', views.index, name='index'),
    path('tienda.html', views.tienda, name='tienda'),
    path('carrito.html', views.carrito, name='carrito'),
    path('login.html', views.login, name='login'),
    path('gift-cards.html', views.gift_cards, name='gift_cards'),
    path('admin.html', views.admin_panel, name='admin_panel'),
    path('busqueda.html', views.busqueda, name='busqueda'),
    path('ofertas.html', views.ofertas, name='ofertas'),
    path('pcgaming.html', views.pcgaming, name='pcgaming'),
    path('perfil.html', views.perfil, name='perfil'),
    path('topventas.html', views.topventas, name='topventas'),

    # APIs del panel admin visual para crear, editar o eliminar juegos.
    path('api/admin/juegos/crear/', views.admin_crear_juego),
    path('api/admin/juegos/<int:juego_id>/eliminar/', views.admin_eliminar_juego),
    path('api/admin/juegos/<int:juego_id>/editar/', views.admin_editar_juego),

    # APIs de compras e historial.
    path('api/compras/crear/', views.crear_compra),
    path('api/compras/usuario/', views.compras_usuario),
    path('api/admin/usuarios-compras/', views.admin_usuarios_compras),
]
