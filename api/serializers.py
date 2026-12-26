from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from posts.models import Comment, Tag, post as Post


##### a serializer changes a model object to JSON, and it also checks the JSON a user sends to us
##### it is like ModelForm but for an API

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name']


class PostSerializer(serializers.ModelSerializer):
    ##### shows the username, not the id. ReadOnlyField means a user can not send the author, we set it in the view
    ##### allow_null is for old posts without an author, they show "author": null
    author = serializers.ReadOnlyField(source='author.username', allow_null=True)

    class Meta:
        model = Post
        fields = [
            'id', 'post_title', 'post_content', 'post_image',
            'author', 'tags', 'published_date', 'updated_date',
        ]
        # a post can have no tags, same as PostForm
        extra_kwargs = {'tags': {'required': False, 'allow_empty': True}}


class CommentSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username', allow_null=True)

    class Meta:
        model = Comment
        fields = ['id', 'comment', 'user', 'post', 'published_date']
        # the post comes from the url, so a user can not move a comment to another post
        read_only_fields = ['post']


class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password']
        extra_kwargs = {
            # write_only: we accept the password but never send it back
            'password': {'write_only': True},
            # these are optional in User, but our register page needs them so the API does too
            'email': {'required': True, 'allow_blank': False},
            'first_name': {'required': True, 'allow_blank': False},
            'last_name': {'required': True, 'allow_blank': False},
        }

    ##### validate_<field name> runs for one field. The register page also treats Alice and alice as the same name
    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError('A user with that username already exists.')
        return value

    ##### validate runs for all fields together. Here we use the password rules from settings.py
    def validate(self, attrs):
        try:
            validate_password(attrs['password'], user=User(**attrs))
        except DjangoValidationError as error:
            raise serializers.ValidationError({'password': error.messages})
        return attrs

    ##### the normal create() would save the password as plain text, create_user() hashes it
    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
