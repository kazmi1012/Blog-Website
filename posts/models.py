from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


# Create your models here.

class Tag(models.Model):
    name = models.CharField(max_length=255)
    

    def __str__(self):
        return self.name

    
class post(models.Model):
    post_title = models.CharField(max_length=50)
    post_content = models.TextField()
    ##### NEW: the user who wrote this post. One user can have many posts, but a post has only one author
    ##### null=True: old posts have no author, so the database must allow it to be empty
    ##### blank=True: same thing but for forms, so we can still save old posts in the admin page
    ##### SET_NULL: if the user is deleted we keep the post and only make the author empty (CASCADE would delete the post too)
    ##### related_name: lets us write user.posts.all() instead of user.post_set.all()
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='posts')
    ##### BUG FIX 7: original code:
    # published_date = models.DateTimeField(auto_now=True)
    ##### auto_now changes the date every time we save, so editing an old post made it look new
    ##### auto_now_add sets the date only once, when the post is created
    published_date = models.DateTimeField(auto_now_add=True)
    ##### NEW: here we do want auto_now, cause this is the date of the last edit
    ##### null=True cause old posts have no value for this new column
    updated_date = models.DateTimeField(auto_now=True, null=True)
    tags = models.ManyToManyField(Tag)
    post_image = models.ImageField(upload_to= 'Post', default='Post/1.png')
    


    def __str__(self):
        return self.post_title

    ##### NEW: tells Django the url of a post. CreateView and UpdateView go here after saving
    def get_absolute_url(self):
        return reverse('post', args=[self.id])


class Comment(models.Model):

    comment = models.TextField()
    post = models.ForeignKey(post, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE,null=True)
    published_date = models.DateTimeField(auto_now_add=True, null=True)

    ##### this comment can have many comment but it can only have one POST linked to it so it is many to one relationship
    ##### the comment class is refering to the posts on post


