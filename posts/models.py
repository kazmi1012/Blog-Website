from django.db import models
from django.contrib.auth.models import User


# Create your models here.

class Tag(models.Model):
    name = models.CharField(max_length=255)
    

    def __str__(self):
        return self.name

    
class post(models.Model):
    post_title = models.CharField(max_length=50)
    post_content = models.TextField()
    published_date = models.DateTimeField(auto_now=True)
    tags = models.ManyToManyField(Tag)
    post_image = models.ImageField(upload_to= 'Post', default='Post/1.png')
    


    def __str__(self):
        return self.post_title


class Comment(models.Model):

    comment = models.TextField()
    post = models.ForeignKey(post, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE,null=True)
    published_date = models.DateTimeField(auto_now_add=True, null=True)

    ##### this comment can have many comment but it can only have one POST linked to it so it is many to one relationship
    ##### the comment class is refering to the posts on post


