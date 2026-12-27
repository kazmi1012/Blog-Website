from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


# Create your models here.

class Tag(models.Model):
    name = models.CharField(max_length=255)
    

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('category', args=[self.id])


class post(models.Model):
    post_title = models.CharField(max_length=50)
    post_content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='posts')
    published_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True, null=True)
    tags = models.ManyToManyField(Tag)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='posts')
    post_image = models.ImageField(upload_to= 'Post', default='Post/1.png')
    


    def __str__(self):
        return self.post_title

    def get_absolute_url(self):
        return reverse('post', args=[self.id])


class Comment(models.Model):

    comment = models.TextField()
    post = models.ForeignKey(post, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE,null=True)
    published_date = models.DateTimeField(auto_now_add=True, null=True)

    ##### this comment can have many comment but it can only have one POST linked to it so it is many to one relationship
    ##### the comment class is refering to the posts on post


