"""Vistas y APIs principales del proyecto GameKeys.

Este archivo conecta los HTML con Django y también maneja las APIs de juegos,
usuarios, compras, stock e historial.
"""

import json
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from pathlib import Path
from django.http import JsonResponse
from .models import Juego, Compra
from decimal import Decimal
from django.utils import timezone
from django.shortcuts import render
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.db import transaction

# Dominios aceptados para registrar usuarios en la página.
DOMINIOS_CORREO_PERMITIDOS = [
    'gmail.com',
    'hotmail.com',
    'outlook.com',
    'live.com',
    'icloud.com',
    'yahoo.com',
    'proton.me',
    'protonmail.com',
    'duocuc.cl',
    'inacapmail.cl',
    'usm.cl',
]


# Verifica que el correo tenga formato correcto y dominio permitido.
def correo_valido(email):
    email = email.strip().lower()

    try:
        validate_email(email)
    except ValidationError:
        return False

    if '@' not in email:
        return False

    dominio = email.split('@')[-1]
    return dominio in DOMINIOS_CORREO_PERMITIDOS


# Muestra la página principal.
def index(request):
    return render(request, 'index.html')

# Muestra la tienda completa.
def tienda(request):
    return render(request, 'tienda.html')

# Muestra el carrito de compras.
def carrito(request):
    return render(request, 'carrito.html')

# Muestra la pantalla de login y registro.
def login(request):
    return render(request, 'login.html')

# Muestra la sección de gift cards.
def gift_cards(request):
    return render(request, 'gift-cards.html')

# Muestra el panel visual del administrador web.
def admin_panel(request):
    return render(request, 'admin.html')

# Muestra la página de resultados de búsqueda.
def busqueda(request):
    return render(request, 'busqueda.html')

# Muestra la página de juegos en oferta.
def ofertas(request):
    return render(request, 'ofertas.html')

# Muestra la categoría PC Gaming.
def pcgaming(request):
    return render(request, 'pcgaming.html')

# Muestra el perfil e historial del usuario.
def perfil(request):
    return render(request, 'perfil.html')

# Muestra los juegos más vendidos.
def topventas(request):
    return render(request, 'topventas.html')

# API que entrega al frontend los juegos desde la base de datos y datos extra del JSON.
def api_datos(request):
    ruta_json = Path(__file__).resolve().parent / 'static' / 'js' / 'data.json'
    with open(ruta_json, encoding='utf-8') as archivo:
        data = json.load(archivo)
    juegos_django = [juego.to_dict() for juego in Juego.objects.all().order_by('-id')]
    data['juegos'] = juegos_django
    return JsonResponse(data)

# API del panel admin para crear juegos en la base de datos.
@csrf_exempt
@require_http_methods(["POST"])
def admin_crear_juego(request):
    try:
        datos = json.loads(request.body)

        juego = Juego.objects.create(
            nombre=datos.get('nombre', ''),
            precio=datos.get('precio', 0),
            stock=datos.get('stock', 0),
            ventas=datos.get('ventas', 0),
            genero=datos.get('genero', ''),
            desarrollador=datos.get('desarrollador', ''),
            plataformas=', '.join(datos.get('plataformas', ['PC'])),
            imagen=datos.get('imagen', ''),
            descuento=datos.get('descuento', 0),
            descripcion=datos.get('descripcion', ''),
            video_url=datos.get('videoUrl') or None,
        )

        return JsonResponse({'ok': True, 'juego': juego.to_dict()})

    except Exception as e:
        return JsonResponse({'ok': False, 'error': str(e)}, status=400)

# API del panel admin para eliminar juegos por ID.
@csrf_exempt
@require_http_methods(["DELETE"])
def admin_eliminar_juego(request, juego_id):
    try:
        juego = Juego.objects.get(id=juego_id)
        juego.delete()
        return JsonResponse({'ok': True})

    except Juego.DoesNotExist:
        return JsonResponse({'ok': False, 'error': 'Juego no encontrado'}, status=404)

# API del panel admin para editar datos de un juego existente.
@csrf_exempt
@require_http_methods(["POST"])
def admin_editar_juego(request, juego_id):
    try:
        datos = json.loads(request.body)

        juego = Juego.objects.get(id=juego_id)

        juego.nombre = datos.get('nombre', juego.nombre)
        juego.precio = datos.get('precio', juego.precio)
        juego.stock = datos.get('stock', juego.stock)
        juego.genero = datos.get('genero', juego.genero)
        juego.desarrollador = datos.get('desarrollador', juego.desarrollador)
        juego.plataformas = ', '.join(datos.get('plataformas', juego.plataformas_lista()))
        juego.imagen = datos.get('imagen', juego.imagen)
        juego.descuento = datos.get('descuento', juego.descuento)
        juego.descripcion = datos.get('descripcion', juego.descripcion)
        juego.video_url = datos.get('videoUrl') or None

        juego.save()

        return JsonResponse({'ok': True, 'juego': juego.to_dict()})

    except Juego.DoesNotExist:
        return JsonResponse({'ok': False, 'error': 'Juego no encontrado'}, status=404)

    except Exception as e:
        return JsonResponse({'ok': False, 'error': str(e)}, status=400)

# API para registrar usuarios normales usando el sistema User de Django.
@csrf_exempt
@require_http_methods(["POST"])
def registrar_usuario(request):
    try:
        datos = json.loads(request.body)

        nombre = datos.get('nombre', '').strip()
        email = datos.get('email', '').strip().lower()
        password = datos.get('password', '')

        if not nombre or not email or not password:
            return JsonResponse({'ok': False, 'error': 'Faltan datos'}, status=400)

        if not correo_valido(email):
            return JsonResponse({
                'ok': False,
                'error': 'Correo no válido. Usa Gmail, Hotmail, Outlook, iCloud, USM o correo institucional permitido.'
            }, status=400)

        if len(password) < 6:
            return JsonResponse({'ok': False, 'error': 'La contraseña debe tener al menos 6 caracteres'}, status=400)

        if User.objects.filter(username=email).exists():
            return JsonResponse({'ok': False, 'error': 'Este correo ya está registrado'}, status=400)

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=nombre
        )

        return JsonResponse({
            'ok': True,
            'usuario': {
                'nombre': user.first_name,
                'email': user.email,
                'rol': 'user'
            }
        })

    except Exception as e:
        return JsonResponse({'ok': False, 'error': str(e)}, status=400)


# API para iniciar sesión validando correo y contraseña en Django.
@csrf_exempt
@require_http_methods(["POST"])
def login_usuario(request):
    try:
        datos = json.loads(request.body)
        email = datos.get('email', '').strip().lower()
        password = datos.get('password', '')

        try:
            validate_email(email)
        except ValidationError:
            return JsonResponse({'ok': False, 'error': 'Ingresa un correo válido'}, status=400)

        user = authenticate(request, username=email, password=password)

        if user is None:
            return JsonResponse({'ok': False, 'error': 'Correo o contraseña incorrectos'}, status=400)
        auth_login(request, user)

        return JsonResponse({
            'ok': True,
            'usuario': {
                'nombre': user.first_name or user.username,
                'email': user.email,
                'rol': 'admin' if user.is_staff else 'user'
            }
        })

    except Exception as e:
        return JsonResponse({'ok': False, 'error': str(e)}, status=400)

# API que registra una compra, valida stock y descuenta unidades compradas.
@csrf_exempt
@require_http_methods(["POST"])
def crear_compra(request):
    try:
        datos = json.loads(request.body)

        usuario_email = datos.get('usuarioEmail', '').strip().lower()
        email_entrega = datos.get('emailEntrega', '').strip().lower()
        metodo = datos.get('metodo', '').strip()
        items = datos.get('items', [])

        # Compatibilidad con versiones antiguas del carrito:
        # si solo llega "email", se usa como usuario y como correo de entrega.
        if not usuario_email:
            usuario_email = datos.get('email', '').strip().lower()

        if not email_entrega:
            email_entrega = datos.get('email', '').strip().lower()

        if not usuario_email:
            return JsonResponse({'ok': False, 'error': 'Debes iniciar sesión para comprar'}, status=400)

        if not email_entrega:
            return JsonResponse({'ok': False, 'error': 'Ingresa un correo de entrega'}, status=400)

        try:
            validate_email(email_entrega)
        except ValidationError:
            return JsonResponse({'ok': False, 'error': 'El correo de entrega no es válido'}, status=400)

        if not metodo:
            return JsonResponse({'ok': False, 'error': 'Método de pago no seleccionado'}, status=400)

        if not items:
            return JsonResponse({'ok': False, 'error': 'El carrito está vacío'}, status=400)

        try:
            usuario = User.objects.get(username=usuario_email)
        except User.DoesNotExist:
            return JsonResponse({'ok': False, 'error': 'El usuario no existe o no inició sesión'}, status=404)

        # Prepara los items y suma cuántas unidades se necesitan por cada juego.
        # Esto evita que el stock baje de 0 cuando se compran varias unidades.
        items_preparados = []
        stock_requerido = {}

        # Recorre los productos del carrito para validar cantidades y stock.
        for item in items:
            try:
                cantidad = int(item.get('cantidad', 1))
            except (ValueError, TypeError):
                cantidad = 1

            if cantidad < 1:
                cantidad = 1

            tipo = item.get('tipo', 'juego')
            juego_id = item.get('juegoId') if tipo == 'juego' else None

            if tipo == 'juego':
                if not juego_id:
                    return JsonResponse({
                        'ok': False,
                        'error': f'El juego "{item.get("nombre", "")}" no tiene ID válido'
                    }, status=400)

                try:
                    juego_id = int(juego_id)
                except (ValueError, TypeError):
                    return JsonResponse({
                        'ok': False,
                        'error': f'El juego "{item.get("nombre", "")}" tiene ID inválido'
                    }, status=400)

                stock_requerido[juego_id] = stock_requerido.get(juego_id, 0) + cantidad

            try:
                precio = Decimal(str(item.get('precio', 0))).quantize(Decimal('0.01'))
            except Exception:
                return JsonResponse({
                    'ok': False,
                    'error': f'Precio inválido en "{item.get("nombre", "")}"'
                }, status=400)

            items_preparados.append({
                'tipo': tipo,
                'juego_id': juego_id,
                'nombre': item.get('nombre', ''),
                'plataforma': item.get('plataforma', ''),
                'cantidad': cantidad,
                'precio': precio,
            })

        # Ejecuta todo como una sola operación: si falla algo, no guarda nada.
        with transaction.atomic():
            # Bloquea los juegos mientras se valida y descuenta el stock.
            # Así el stock no puede quedar negativo.
            juegos = {
                juego.id: juego
                for juego in Juego.objects.select_for_update().filter(id__in=stock_requerido.keys())
            }

            # Valida que todos los juegos existan y tengan stock suficiente.
            for juego_id, cantidad_necesaria in stock_requerido.items():
                juego = juegos.get(juego_id)

                if not juego:
                    return JsonResponse({
                        'ok': False,
                        'error': 'Uno de los juegos ya no existe'
                    }, status=404)

                if juego.stock <= 0:
                    return JsonResponse({
                        'ok': False,
                        'error': f'"{juego.nombre}" está sin stock'
                    }, status=400)

                if juego.stock < cantidad_necesaria:
                    return JsonResponse({
                        'ok': False,
                        'error': f'No hay stock suficiente para "{juego.nombre}". Disponible: {juego.stock}'
                    }, status=400)

            items_limpios = []
            subtotal = Decimal('0.00')

            for item in items_preparados:
                subtotal += item['precio'] * item['cantidad']

                items_limpios.append({
                    'juegoId': item['juego_id'],
                    'nombre': item['nombre'],
                    'plataforma': item['plataforma'],
                    'cantidad': item['cantidad'],
                    'precio': float(item['precio']),
                    'tipo': item['tipo'],
                })

            iva = (subtotal * Decimal('0.21')).quantize(Decimal('0.01'))
            total = (subtotal + iva).quantize(Decimal('0.01'))

            pedido_id = f"GK-{usuario.id}-{int(timezone.now().timestamp() * 1000)}"

            # Guarda la compra en la base de datos.
            compra = Compra.objects.create(
                usuario=usuario,
                pedido_id=pedido_id,
                email=email_entrega,
                metodo=metodo,
                subtotal=subtotal,
                iva=iva,
                total=total,
                items=items_limpios,
            )

            # Descuenta stock y suma ventas solo después de crear la compra correctamente.
            # Descuenta el stock comprado y aumenta las ventas del juego.
            for juego_id, cantidad_comprada in stock_requerido.items():
                juego = juegos[juego_id]
                juego.stock = max(juego.stock - cantidad_comprada, 0)
                juego.ventas = (juego.ventas or 0) + cantidad_comprada
                juego.save(update_fields=['stock', 'ventas'])

        return JsonResponse({
            'ok': True,
            'compra': compra.to_dict()
        })

    except Exception as e:
        return JsonResponse({'ok': False, 'error': str(e)}, status=400)

# Devuelve solo las compras del usuario indicado.
def compras_usuario(request):
    email = request.GET.get('email', '').strip().lower()

    if not email:
        return JsonResponse({'ok': False, 'error': 'Falta email'}, status=400)

    try:
        usuario = User.objects.get(username=email)
    except User.DoesNotExist:
        return JsonResponse({'ok': False, 'error': 'Usuario no encontrado'}, status=404)

    compras = Compra.objects.filter(usuario=usuario).order_by('-fecha')

    return JsonResponse({
        'ok': True,
        'compras': [compra.to_dict() for compra in compras]
    })


# Devuelve todos los usuarios con sus compras para el panel admin.
def admin_usuarios_compras(request):
    usuarios = User.objects.all().order_by('-date_joined')

    data = []

    for usuario in usuarios:
        compras = Compra.objects.filter(usuario=usuario).order_by('-fecha')

        data.append({
            'id': usuario.id,
            'nombre': usuario.first_name or usuario.username,
            'email': usuario.email,
            'rol': 'admin' if usuario.is_staff else 'user',
            'fecha_registro': usuario.date_joined.strftime('%d/%m/%Y %H:%M'),
            'total_compras': compras.count(),
            'compras': [compra.to_dict() for compra in compras],
        })

    return JsonResponse({
        'ok': True,
        'usuarios': data
    })