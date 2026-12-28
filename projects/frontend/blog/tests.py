from django.test import TransactionTestCase
from django.core.management import call_command
from django.contrib.auth import get_user_model
from .models import Post

class BlogTests(TransactionTestCase):
    def test_bootstrap_is_idempotent(self):
        call_command("bootstrap_blog")
        post = Post.objects.get(pk=1)
        self.assertEqual(post.title, "Welcome to KloudKode Kubernetes Labs")
        post.title = "Student post"
        post.save()
        call_command("bootstrap_blog")
        self.assertEqual(Post.objects.get(pk=1).title, "Student post")
        self.assertFalse(get_user_model().objects.get(username="kloudkode-system").has_usable_password())

    def test_homepage_and_edit_access(self):
        call_command("bootstrap_blog")
        self.assertContains(self.client.get("/"), "KloudKode Labs Blog")
        self.assertEqual(self.client.get("/post/new/").status_code, 302)
        self.assertEqual(self.client.get("/post/1/edit/").status_code, 302)
