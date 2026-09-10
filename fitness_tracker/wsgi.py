"""
WSGI config for fitness_tracker project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/4.2/howto/deployment/wsgi/
"""

import os
from pathlib import Path

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fitness_tracker.settings')

application = get_wsgi_application()

if os.environ.get('VERCEL') == '1':
    try:
        from django.conf import settings
        from django.core.management import call_command

        db_path = Path(settings.DATABASES['default']['NAME'])
        db_path.parent.mkdir(parents=True, exist_ok=True)
        call_command('migrate', verbosity=0, interactive=False)
    except Exception as exc:
        print('Vercel startup migration error:', exc)
