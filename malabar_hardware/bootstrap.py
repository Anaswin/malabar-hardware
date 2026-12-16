"""Cold-start setup for the hosted demo.

The deployed filesystem is read-only apart from a per-instance temp directory
that is wiped whenever the instance restarts, so the demo database is rebuilt
from migrations and the seed command the first time an instance serves a
request. Nothing here runs during local development.
"""

import pathlib
import threading

from django.conf import settings
from django.core.management import call_command

_build_lock = threading.Lock()


def ensure_demo_database():
    """Create and seed the demo database if this instance has not got one yet."""
    db_path = pathlib.Path(settings.DATABASES['default']['NAME'])
    if db_path.exists():
        return False

    with _build_lock:
        if db_path.exists():          # another thread finished while we waited
            return False
        db_path.parent.mkdir(parents=True, exist_ok=True)
        call_command('migrate', interactive=False, verbosity=0)
        call_command('seed_demo', verbosity=0)
        return True
