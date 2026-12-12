# HorizonTechX_SocialMedia
Mini social media platform built with Django: profiles, posts, comments, likes and follow system. Horizon TechX Full Stack internship.
# HorizonTechX_SocialMedia

Social Media Platform - Full Stack Development Internship (Horizon TechX), Task 2

A mini social networking website where users can create profiles, post, comment, like and follow each other.

## Tech Stack

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Django (Python)
- **Database:** SQLite (users, profiles, posts, comments, likes, followers)

## Features

- User registration, login and logout
- User profiles with bio, post count, followers and following count
- Create posts (max 280 characters) and delete your own posts
- Comments on posts
- Like / unlike posts
- Follow / unfollow users
- Home feed with two tabs: **All posts** and **Following**
- People page to search for users and follow them

## JavaScript used

- Like button works without reloading the page (fetch request to the server)
- Live character counter (0/280) in the new post box
- Confirmation box before deleting a post

## How to run

1. Install Python 3 and open a terminal in this folder.

2. Install Django:
   ```
   python -m pip install -r requirements.txt
   ```

3. Create the database:
   ```
   python manage.py migrate
   ```

4. (Optional) Add demo users, posts and comments:
   ```
   python manage.py load_demo
   ```
   Demo logins: `alice`, `bob`, `charlie` - password `demo1234`

5. Start the server:
   ```
   python manage.py runserver
   ```

6. Open **http://127.0.0.1:8000/** in the browser.

## How to use

1. Click **Register** and create an account (or login with a demo user).
2. Write something in the box on the home page and click **Post**.
3. Click the heart to like a post. Click the comment icon to open the post and write a comment.
4. Go to **People**, search for a user and click **Follow**.
5. On the home page click the **Following** tab to see posts of the people you follow.
6. Click **My Profile → Edit profile** to add a bio.

## Project structure

```
HorizonTechX_SocialMedia/
├── manage.py
├── socialmedia/      project settings and main urls
├── network/          the main app
│   ├── models.py     Profile, Post, Comment, Like, Follow
│   ├── views.py      feed, posts, comments, likes, profile, follow
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
├── templates/        HTML pages
└── static/           style.css and script.js
```

## Run the tests

```
python manage.py test
```
