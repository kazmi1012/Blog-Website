# Blog Website

This is a blog website I made with Django while learning it. Users can make an account, log in, read posts, search posts, see posts by tags and comment on posts. Posts and tags are added from the Django admin page.

## What it can do

- register, login and logout
- home page shows all posts, newest first, 4 posts per page
- each post has its own page with image, content and comments
- only logged in users can comment
- tags for posts, a page with all tags and a page for each tag
- search posts by title or content
- upload image for a post (there is a default image if no image is given)
- custom 404 page

## What I learned from this project

- At first I was returning html directly from the views, then I moved to templates with base.html and includes cause it is easier to read and reuse.
- I made models and connected them. A post can have many comments (one to many) and posts and tags are many to many. I had to change the models a few times so there are 8 migrations.
- I used named urls and reverse() so I dont have to hard code the urls everywhere.
- I made forms with ModelForm for comments and changed UserCreationForm and AuthenticationForm for register and login.
- First I wrote my own login and logout views, then I changed to Django's built in LoginView and LogoutView.
- I used Q for searching in title and content at the same time, and Paginator for pages.
- I learned how to upload and show images with ImageField, MEDIA_ROOT and MEDIA_URL.
- I wrote some tests to check that only logged in users can comment.

## Built with

- Python and Django
- SQLite
- Pillow (for images)
- HTML, CSS and Bootstrap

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

Then open http://127.0.0.1:8000/ and go to http://127.0.0.1:8000/admin/ to add posts and tags.

To run the tests:

```bash
python manage.py test
```
