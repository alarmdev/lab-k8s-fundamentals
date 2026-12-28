"""Migrate and seed the demo idempotently; serialize PostgreSQL replicas."""
import json
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.core.management.color import no_style
from django.db import connection
from django.utils import timezone
from django.conf import settings
from blog.models import Post

class Command(BaseCommand):
    help = "Initialize the KloudKode blog database without overwriting existing content."

    def handle(self, *args, **options):
        lock = None
        if connection.vendor == "postgresql":
            # Hold a separate connection so migration connection resets cannot release the lock early.
            import psycopg
            cfg = connection.settings_dict
            lock = psycopg.connect(dbname=cfg["NAME"], host=cfg["HOST"], port=cfg["PORT"],
                                   user=cfg["USER"], password=cfg["PASSWORD"], connect_timeout=5, autocommit=True)
            lock.execute("SELECT pg_advisory_lock(715421)")
        try:
            call_command("migrate", interactive=False, verbosity=0)
            author, created = get_user_model().objects.get_or_create(username="kloudkode-system")
            if created:
                author.set_unusable_password()
                author.save(update_fields=["password"])
            entry = json.loads((settings.BASE_DIR / "posts.json").read_text())[0]["fields"]
            _, seeded = Post.objects.get_or_create(pk=1, defaults={
                "author": author, "title": entry["title"], "text": entry["text"],
                "created_date": timezone.now(), "published_date": timezone.now(),
            })
            if seeded:
                # Explicit fixture PK must not collide with the next auto-generated ID.
                with connection.cursor() as cursor:
                    for sql in connection.ops.sequence_reset_sql(no_style(), [Post]):
                        cursor.execute(sql)
            self.stdout.write("KloudKode Labs database ready.")
        finally:
            if lock is not None:
                lock.close()
