import os

from config.wsgi import application as app

# Serverless cold start: build the throwaway demo database (no-op when DATABASE_URL is set,
# because migrate is then already applied).
if os.getenv("VERCEL") and not os.getenv("DATABASE_URL"):
    from django.core.management import call_command

    call_command("migrate", interactive=False, verbosity=0)
