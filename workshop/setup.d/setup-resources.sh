#!/bin/bash
set -euo pipefail
# Generate credentials once for the session, even if its setup script runs again.
umask 077
state="$HOME/.kloudkode-workshop"
mkdir -p "$state"
chmod 700 "$state"
if [[ ! -s "$state/database-password" ]]; then
  python3 -c 'import secrets; print(secrets.token_hex(24))' > "$state/database-password"
fi
if [[ ! -s "$state/django-key" ]]; then
  python3 -c 'import secrets; print(secrets.token_hex(32))' > "$state/django-key"
fi
ytt -f templates \
  -v SESSION_NAMESPACE="$SESSION_NAMESPACE" \
  -v INGRESS_DOMAIN="$INGRESS_DOMAIN" \
  -v POLICY_ENGINE="$POLICY_ENGINE" \
  -v DATABASE_PASSWORD="$(cat "$state/database-password")" \
  -v DJANGO_SECRET_KEY="$(cat "$state/django-key")" \
  --output-files exercises
find exercises -type d -exec chmod 0755 {} \;
find exercises -type f -exec chmod 0644 {} \;
chmod 0600 exercises/database/secret.yaml
