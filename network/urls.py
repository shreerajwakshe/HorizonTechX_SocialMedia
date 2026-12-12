from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("post/create/", views.create_post, name="create_post"),
    path("post/<int:post_id>/", views.post_detail, name="post_detail"),
    path("post/<int:post_id>/comment/", views.add_comment, name="add_comment"),
    path("post/<int:post_id>/like/", views.like_post, name="like_post"),
    path("post/<int:post_id>/delete/", views.delete_post, name="delete_post"),
    path("people/", views.people, name="people"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),
    path("profile/<str:username>/", views.profile, name="profile"),
    path("profile/<str:username>/follow/", views.follow_toggle, name="follow_toggle"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="network/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]
