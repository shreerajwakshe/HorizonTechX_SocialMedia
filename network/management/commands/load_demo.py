from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from network.models import Profile, Post, Comment, Like, Follow


class Command(BaseCommand):
    help = "Adds demo users, posts, comments, likes and follows"

    def handle(self, *args, **kwargs):
        users = {}
        for username, bio in [
            ("alice", "Coffee, code and cricket ☕"),
            ("bob", "Second year CSE student. Learning Django."),
            ("charlie", "Photographer. Mumbai local train lover 🚆"),
        ]:
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password("demo1234")
                user.save()
            profile, c = Profile.objects.get_or_create(user=user)
            profile.bio = bio
            profile.save()
            users[username] = user

        if Post.objects.count() == 0:
            p1 = Post.objects.create(user=users["alice"], content="Just finished my first Django project! 🎉")
            p2 = Post.objects.create(user=users["bob"], content="Anyone up for a hackathon this weekend?")
            p3 = Post.objects.create(user=users["charlie"], content="Sunset at Marine Drive was unreal today 🌇")
            p4 = Post.objects.create(user=users["alice"], content="Tip: always commit your code before trying something new.")

            Comment.objects.create(post=p1, user=users["bob"], text="Congrats Alice! Share the GitHub link.")
            Comment.objects.create(post=p1, user=users["charlie"], text="Awesome work 👏")
            Comment.objects.create(post=p2, user=users["alice"], text="Count me in!")

            Like.objects.create(post=p1, user=users["bob"])
            Like.objects.create(post=p1, user=users["charlie"])
            Like.objects.create(post=p3, user=users["alice"])

        Follow.objects.get_or_create(follower=users["bob"], followed=users["alice"])
        Follow.objects.get_or_create(follower=users["alice"], followed=users["charlie"])

        self.stdout.write("Demo data added! Login with alice / bob / charlie and password demo1234")
