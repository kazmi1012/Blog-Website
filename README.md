# Blog Website

This is a blog website I made with Django while learning it. Users can make an account, log in, read posts, search posts, see posts by tags and comment on posts. Logged in users can also write their own posts, and edit or delete them. Tags and categories are added from the Django admin page. It also has a REST API.

## What it can do

- register, login and logout
- home page shows all posts, newest first, 4 posts per page
- each post has its own page with image, content and comments
- only logged in users can comment
- logged in users can create posts, and only the author can edit or delete them
- tags for posts, a page with all tags and a page for each tag
- categories menu, each category has a page with its posts
- search posts by title or content
- upload image for a post (there is a default image if no image is given)
- custom 404 page
- REST API for accounts, posts, comments and tags

## What I learned from this project

- At first I was returning html directly from the views, then I moved to templates with base.html and includes cause it is easier to read and reuse.
- I made models and connected them. A post can have many comments (one to many) and posts and tags are many to many. I had to change the models a few times so there are 11 migrations.
- I used named urls and reverse() so I dont have to hard code the urls everywhere.
- I made forms with ModelForm for comments and changed UserCreationForm and AuthenticationForm for register and login.
- First I wrote my own login and logout views, then I changed to Django's built in LoginView and LogoutView.
- I used Q for searching in title and content at the same time, and Paginator for pages.
- I learned how to upload and show images with ImageField, MEDIA_ROOT and MEDIA_URL.
- I wrote some tests to check that only logged in users can comment.

## Built with

- Python and Django
- Django REST framework
- SQLite
- Pillow (for images)
- HTML, CSS and Bootstrap

## REST API

| URL | Methods | What it does |
| --- | --- | --- |
| `/api/auth/register/` | POST | make an account |
| `/api/auth/login/` | POST | get a token |
| `/api/auth/logout/` | POST | delete the token |
| `/api/posts/` | GET, POST | list or create posts |
| `/api/posts/<id>/` | GET, PUT, PATCH, DELETE | read, edit or delete a post |
| `/api/posts/<id>/comments/` | GET, POST | list or add comments of a post |
| `/api/comments/<id>/` | GET, PUT, PATCH, DELETE | read, edit or delete a comment |
| `/api/tags/` | GET | list the tags |

- anyone can read, but you must be logged in to write
- only the author can edit or delete a post or comment
- lists show 10 items per page, use `?page=2` for the next page
- search posts with `/api/posts/?search=django`
- login is limited to 5 tries per minute

After login, send the token in the header of each request:

```
Authorization: Token <your token>
```

## How to run it

You need Python 3.12 or newer.

```bash
git clone https://github.com/kazmi1012/Blog-Website.git
cd Blog-Website

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Then open http://127.0.0.1:8000/ and go to http://127.0.0.1:8000/admin/ to add tags and categories. You can write posts from the website after you log in.

To run the tests:

```bash
python manage.py test
```
