"""
WSGI config for malabar_hardware project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'malabar_hardware.settings')

application = get_wsgi_application()

# Hosted demo: build the seeded database on the first request to an instance.
if os.environ.get('VERCEL'):
    from malabar_hardware.bootstrap import ensure_demo_database

    ensure_demo_database()
