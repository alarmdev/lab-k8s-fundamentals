from django.contrib.auth.views import LoginView, LogoutView
from django.http import HttpResponseForbidden
from django.urls import path
from . import views

class SecureLoginView(LoginView):
    def dispatch(self, request, *args, **kwargs):
        if not request.is_secure():
            return HttpResponseForbidden("Use the workshop HTTPS endpoint to sign in.")
        return super().dispatch(request, *args, **kwargs)

urlpatterns = [
    path("", views.post_list, name="post_list"),
    path("login/", SecureLoginView.as_view(template_name="blog/login.html"), name="login"),
    path("logout/", LogoutView.as_view(next_page="post_list"), name="logout"),
    path("post/<int:pk>/", views.post_detail, name="post_detail"),
    path("post/<int:pk>/edit/", views.post_edit, name="post_edit"),
    path("post/new/", views.post_new, name="post_new"),
]
