#!/bin/bash
set -euo pipefail
cd /opt/app-root/src
mkdir -p /opt/app-root/src/data
# The PVC is attached to this path in the persistence lesson.
mkdir -p /opt/app-root/media/images
# The database can be still starting when the deployment rolls out.
for attempt in $(seq 1 45); do
  if python manage.py bootstrap_blog; then
    exec gunicorn frontend.wsgi:application \
      --bind "0.0.0.0:${PORT:-8080}" --workers 1 --threads 2 \
      --access-logfile - --error-logfile - --preload
  fi
  echo "Waiting for database (attempt $attempt/45)" >&2
  sleep 2
done
exit 1
