"""
Entry point Vercel's Python runtime looks for.

Vercel's @vercel/python builder loads this file and expects a module-level
WSGI-callable named `app` — it detects Django/Flask-style apps automatically
and routes incoming requests to it.
"""
import os
import sys

# Make the project root importable (this file lives in api/, one level down).
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'zoho_crm.settings')

from django.core.wsgi import get_wsgi_application  # noqa: E402

app = get_wsgi_application()
