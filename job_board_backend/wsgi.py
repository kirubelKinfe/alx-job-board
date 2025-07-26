"""
WSGI config for job_board_backend project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.0/howto/deployment/wsgi/
"""

import os
import sys

# Add error handling for Vercel deployment
try:
    from django.core.wsgi import get_wsgi_application
    
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "job_board_backend.settings")
    
    # Test basic Django setup
    import django
    django.setup()
    print("✅ Django setup successful in WSGI", file=sys.stderr)
    
    application = get_wsgi_application()
    print("✅ WSGI application created successfully", file=sys.stderr)
    
    # Vercel expects 'app' variable
    app = application
    
except Exception as e:
    # Log the error for debugging
    print(f"❌ Error initializing Django application: {str(e)}", file=sys.stderr)
    import traceback
    traceback.print_exc(file=sys.stderr)
    
    # Create a simple fallback application
    def fallback_application(environ, start_response):
        status = '500 Internal Server Error'
        response_headers = [('Content-type', 'application/json')]
        start_response(status, response_headers)
        return [b'{"error": "Django application failed to start"}']
    
    application = fallback_application
    app = fallback_application
