FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8080
RUN apt-get update && apt-get install -y --no-install-recommends bash procps curl \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd -g 1001 lab && useradd -u 1001 -g 1001 -m -d /opt/app-root lab \
    && mkdir -p /opt/app-root/src /opt/app-root/media \
    && chown -R 1001:1001 /opt/app-root
WORKDIR /opt/app-root/src
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=1001:1001 . .
RUN chmod +x app.sh warpdrive && install -m 0755 warpdrive /usr/local/bin/warpdrive
USER 1001
RUN python manage.py collectstatic --noinput
EXPOSE 8080
CMD ["./app.sh"]
