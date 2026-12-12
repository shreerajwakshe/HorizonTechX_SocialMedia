from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Profile, Post, Comment, Like, Follow


class NetworkTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="test12345")
        self.bob = User.objects.create_user(username="bob", password="test12345")
        self.post = Post.objects.create(user=self.bob, content="Hello from Bob")

    def login(self, username="alice"):
        self.client.login(username=username, password="test12345")

    def test_register_creates_profile(self):
        self.client.post(reverse("register"), {
            "username": "newuser", "password1": "StrongPass#2026", "password2": "StrongPass#2026",
        })
        self.assertTrue(Profile.objects.filter(user__username="newuser").exists())

    def test_home_shows_posts_to_everyone(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Hello from Bob")

    def test_anonymous_cannot_post(self):
        response = self.client.post(reverse("create_post"), {"content": "hi"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Post.objects.count(), 1)

    def test_create_post_and_validation(self):
        self.login()
        self.client.post(reverse("create_post"), {"content": "My first post"})
        self.assertTrue(Post.objects.filter(user=self.alice, content="My first post").exists())
        self.client.post(reverse("create_post"), {"content": "   "})
        self.client.post(reverse("create_post"), {"content": "x" * 300})
        self.assertEqual(Post.objects.filter(user=self.alice).count(), 1)

    def test_like_and_unlike(self):
        self.login()
        response = self.client.post(reverse("like_post", args=[self.post.id]))
        self.assertEqual(response.json(), {"liked": True, "count": 1})
        response = self.client.post(reverse("like_post", args=[self.post.id]))
        self.assertEqual(response.json(), {"liked": False, "count": 0})

    def test_comment(self):
        self.login()
        self.client.post(reverse("add_comment", args=[self.post.id]), {"text": "Nice!"})
        self.assertEqual(Comment.objects.count(), 1)
        response = self.client.get(reverse("post_detail", args=[self.post.id]))
        self.assertContains(response, "Nice!")
        self.client.post(reverse("add_comment", args=[self.post.id]), {"text": ""})
        self.assertEqual(Comment.objects.count(), 1)

    def test_follow_unfollow_and_counts(self):
        self.login()
        self.client.post(reverse("follow_toggle", args=["bob"]))
        self.assertTrue(Follow.objects.filter(follower=self.alice, followed=self.bob).exists())
        response = self.client.get(reverse("profile", args=["bob"]))
        self.assertEqual(response.context["followers_count"], 1)
        self.assertTrue(response.context["is_following"])
        self.client.post(reverse("follow_toggle", args=["bob"]))
        self.assertEqual(Follow.objects.count(), 0)

    def test_cannot_follow_yourself(self):
        self.login()
        self.client.post(reverse("follow_toggle", args=["alice"]))
        self.assertEqual(Follow.objects.count(), 0)

    def test_following_feed(self):
        carol = User.objects.create_user(username="carol", password="test12345")
        Post.objects.create(user=carol, content="Carol secret post")
        self.login()
        self.client.post(reverse("follow_toggle", args=["bob"]))
        response = self.client.get(reverse("home"), {"feed": "following"})
        self.assertContains(response, "Hello from Bob")
        self.assertNotContains(response, "Carol secret post")

    def test_only_author_can_delete(self):
        self.login()
        self.client.post(reverse("delete_post", args=[self.post.id]))
        self.assertTrue(Post.objects.filter(id=self.post.id).exists())
        self.client.logout()
        self.login("bob")
        self.client.post(reverse("delete_post", args=[self.post.id]))
        self.assertFalse(Post.objects.filter(id=self.post.id).exists())

    def test_edit_profile_bio(self):
        self.login()
        self.client.post(reverse("edit_profile"), {"bio": "I love Python"})
        self.assertEqual(Profile.objects.get(user=self.alice).bio, "I love Python")
        response = self.client.get(reverse("profile", args=["alice"]))
        self.assertContains(response, "I love Python")

    def test_people_page_and_search(self):
        response = self.client.get(reverse("people"), {"q": "bo"})
        self.assertContains(response, "@bob")
        self.assertNotContains(response, "@alice")
