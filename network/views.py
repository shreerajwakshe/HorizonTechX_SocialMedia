from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Profile, Post, Comment, Like, Follow


def add_post_info(posts, user):
    # adds like count, comment count and "liked by me" to every post
    posts = list(posts)
    for post in posts:
        post.like_count = post.likes.count()
        post.comment_count = post.comments.count()
        post.liked = user.is_authenticated and post.likes.filter(user=user).exists()
    return posts


# ---------- Home feed and posts ----------

def home(request):
    feed = request.GET.get("feed", "all")
    posts = Post.objects.all().order_by("-created_at")

    # "Following" tab shows posts of the people I follow (and my own posts)
    if feed == "following" and request.user.is_authenticated:
        ids = list(Follow.objects.filter(follower=request.user).values_list("followed_id", flat=True))
        ids.append(request.user.id)
        posts = posts.filter(user_id__in=ids)

    posts = add_post_info(posts, request.user)
    return render(request, "network/home.html", {"posts": posts, "feed": feed})


@login_required
@require_POST
def create_post(request):
    content = request.POST.get("content", "").strip()

    if content == "":
        messages.error(request, "Post cannot be empty")
    elif len(content) > 280:
        messages.error(request, "Post can have at most 280 characters")
    else:
        Post.objects.create(user=request.user, content=content)
        messages.success(request, "Post published!")

    return redirect("home")


def post_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    post = add_post_info([post], request.user)[0]
    comments = post.comments.order_by("created_at")
    return render(request, "network/post_detail.html", {"post": post, "comments": comments})


@login_required
@require_POST
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    # only the author can delete the post
    if post.user == request.user:
        post.delete()
        messages.success(request, "Post deleted")
    else:
        messages.error(request, "You can delete only your own posts")

    return redirect("home")


# ---------- Comments and likes ----------

@login_required
@require_POST
def add_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    text = request.POST.get("text", "").strip()

    if text == "":
        messages.error(request, "Comment cannot be empty")
    elif len(text) > 200:
        messages.error(request, "Comment can have at most 200 characters")
    else:
        Comment.objects.create(post=post, user=request.user, text=text)

    return redirect("post_detail", post_id=post.id)


@login_required
@require_POST
def like_post(request, post_id):
    # called from JavaScript (fetch), so it sends back JSON
    post = get_object_or_404(Post, id=post_id)
    like = Like.objects.filter(post=post, user=request.user).first()

    if like:
        like.delete()
        liked = False
    else:
        Like.objects.create(post=post, user=request.user)
        liked = True

    return JsonResponse({"liked": liked, "count": post.likes.count()})


# ---------- Profiles and follow ----------

def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    profile_obj, created = Profile.objects.get_or_create(user=profile_user)

    posts = add_post_info(profile_user.posts.order_by("-created_at"), request.user)

    is_following = False
    if request.user.is_authenticated:
        is_following = Follow.objects.filter(follower=request.user, followed=profile_user).exists()

    context = {
        "profile_user": profile_user,
        "profile": profile_obj,
        "posts": posts,
        "followers_count": profile_user.followers.count(),
        "following_count": profile_user.following.count(),
        "is_following": is_following,
    }
    return render(request, "network/profile.html", context)


@login_required
@require_POST
def follow_toggle(request, username):
    target = get_object_or_404(User, username=username)

    if target == request.user:
        messages.error(request, "You cannot follow yourself")
        return redirect("profile", username=username)

    follow = Follow.objects.filter(follower=request.user, followed=target).first()
    if follow:
        follow.delete()
        messages.success(request, "You unfollowed " + target.username)
    else:
        Follow.objects.create(follower=request.user, followed=target)
        messages.success(request, "You are now following " + target.username)

    return redirect("profile", username=username)


@login_required
def edit_profile(request):
    profile_obj, created = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        profile_obj.bio = request.POST.get("bio", "").strip()[:160]
        profile_obj.save()
        messages.success(request, "Profile updated")
        return redirect("profile", username=request.user.username)

    return render(request, "network/edit_profile.html", {"profile": profile_obj})


def people(request):
    query = request.GET.get("q", "")
    users = User.objects.all().order_by("username")
    if query:
        users = users.filter(username__icontains=query)

    following_ids = []
    if request.user.is_authenticated:
        following_ids = list(Follow.objects.filter(follower=request.user).values_list("followed_id", flat=True))

    return render(request, "network/people.html", {
        "users": users,
        "query": query,
        "following_ids": following_ids,
    })


# ---------- Register ----------

def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(user=user)
            login(request, user)
            messages.success(request, "Welcome, " + user.username + "!")
            return redirect("home")
    else:
        form = UserCreationForm()
    return render(request, "network/register.html", {"form": form})
