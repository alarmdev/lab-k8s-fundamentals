from django.conf import settings
from django.urls import path, include
from django.views.static import serve
from . import healthz

urlpatterns = [
    path("healthz/ready", healthz.ready),
    path("healthz/alive", healthz.alive),
    path("media/<path:path>", serve, {"document_root": settings.MEDIA_ROOT}),
    path("", include("blog.urls")),
]
