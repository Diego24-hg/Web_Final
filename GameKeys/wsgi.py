# Configuración WSGI usada para desplegar Django en servidores web.
"""
WSGI config for GameKeys project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'GameKeys.settings')

application = get_wsgi_application()
