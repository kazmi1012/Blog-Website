# Blog Website (Django)

A full-stack blog application built with **Django 6** and **Python**. Users can register, log in, browse and search posts, filter by tags, and comment on posts. Admins manage content through the Django admin panel.

## Features

- **User accounts**: registration (with email, first and last name), login and logout using Django's built-in authentication views and custom styled forms
- **Posts**: list of posts with image, title and content, newest first, paginated 4 per page
- **Post detail page**: full post with its comments and a comment form
- **Comments**: logged-in users can comment, and each comment is linked to its post and its author
- **Tags**: many-to-many tags on posts, a page listing all tags, and a page per tag
- **Search**: case-insensitive search over post titles and content, with paginated results
- **Image uploads**: post cover images stored under `Media/`, with a default image
- **Shared layout**: a base template, reusable includes (post card), a custom context processor for categories, and a custom 404 page
- **Admin panel**: customised Django admin for managing posts, tags and comments

## What I achieved and learned

I built this project to learn how a real web application works from start to finish with Django:

1. **The MVT pattern (Model, View, Template)**: I started by returning hard-coded HTML from views, then moved to Django templates with template inheritance (`base.html`) and includes, which made the code cleaner and reusable.
2. **Database design with the Django ORM**: I designed models with real relationships: **one-to-many** (a post has many comments, a user has many comments) and **many-to-many** (posts and tags). I worked through schema changes with 8 migrations.
3. **Clean URL routing**: I split URLs per app (`posts`, `accounts`), used named URLs and `reverse()` instead of hard-coded paths, and used `get_object_or_404` for missing posts.
4. **Forms and validation**: I used `ModelForm` for comments and extended `UserCreationForm` and `AuthenticationForm` for sign-up and login, with CSRF protection.
5. **Authentication**: I first wrote my own login and logout views, then replaced them with Django's built-in `LoginView` and `LogoutView`, configured redirects, and stopped logged-in users from seeing the login and register pages again.
6. **Querying and performance basics**: I used `Q` objects for OR search across fields, and `Paginator` for both the home page and search results.
7. **Media handling**: I set up `ImageField` with Pillow, `MEDIA_ROOT` and `MEDIA_URL` for user-uploaded images.
8. **Project organisation**: I split the code into separate apps, added a custom context processor, a custom 404 template, and kept secrets out of the code through environment variables.

This project gave me hands-on experience with building, structuring and debugging a backend web application, which I want to keep growing in an internship.

## Tech stack

- Python 3, Django 6.1
- SQLite (development database)
- Pillow (image uploads)
- HTML, CSS and Bootstrap classes in Django templates

## Project structure

```
├── blog/          # Project settings and root URL configuration
├── posts/         # Posts, tags, comments, search (models, views, templates)
├── accounts/      # Register, login, logout
├── template/      # Shared base.html and 404.html
├── Media/Post/    # Uploaded post images
├── manage.py
└── requirements.txt
```

## Run it locally

```bash
git clone https://github.com/kazmi1012/Blog-Website.git
cd Blog-Website

python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ for the site and http://127.0.0.1:8000/admin/ to add posts and tags.

Optional environment variables:

| Variable | Purpose | Default |
|---|---|---|
| `DJANGO_SECRET_KEY` | Secret key | a development-only key |
| `DJANGO_DEBUG` | `True` or `False` | `True` |

## Main URLs

| URL | Page |
|---|---|
| `/` | Home, all posts (paginated) |
| `/<id>/` | Post detail and comments |
| `/all-tags/` | All tags |
| `/tags/<id>/` | Posts with a tag |
| `/search/?query=...` | Search results |
| `/accounts/register/` | Sign up |
| `/accounts/login/` | Log in |
| `/admin/` | Admin panel |
