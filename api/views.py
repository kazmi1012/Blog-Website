from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.filters import SearchFilter
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from posts.models import Comment, Tag, post as Post

from .permissions import IsAuthorOrReadOnly
from .serializers import CommentSerializer, PostSerializer, RegisterSerializer, TagSerializer


########## accounts ##########

##### here we use APIView, so we write the post() method ourselves
class RegisterView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        # raise_exception=True sends a 400 response with the errors, so we dont need if/else
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


##### ObtainAuthToken is built in. It checks the username and password and gives back {"token": "..."}
##### we only add the limit on login tries, 'login' is the name of the rate in settings.py
class LoginView(ObtainAuthToken):
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'


##### deleting the token is the logout, cause the old token does not work after that
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


########## posts ##########

##### generic views already have the code for list, create, update and delete
##### GET shows all posts, POST makes a new post
class PostListCreateView(generics.ListCreateAPIView):
    # select_related and prefetch_related get the authors and tags together with the posts
    # without them there would be extra database queries for every post
    queryset = Post.objects.select_related('author').prefetch_related('tags').order_by('-id')
    serializer_class = PostSerializer
    filter_backends = [SearchFilter]
    search_fields = ['post_title', 'post_content']  # /api/posts/?search=django

    ##### same as form_valid in PostCreateView, the author is always the logged in user
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


##### GET shows one post, PUT and PATCH edit it, DELETE deletes it
class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Post.objects.select_related('author').prefetch_related('tags')
    serializer_class = PostSerializer
    # both must pass: first the user must be logged in to write, then the user must be the author
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]


########## comments ##########

##### comments of one post, the pk in the url is the id of the post
class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer

    def get_queryset(self):
        # 404 if there is no such post, not an empty list
        post = get_object_or_404(Post, pk=self.kwargs['pk'])
        return post.comment_set.select_related('user').order_by('id')

    def perform_create(self, serializer):
        post = get_object_or_404(Post, pk=self.kwargs['pk'])
        serializer.save(post=post, user=self.request.user)


class CommentDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Comment.objects.select_related('user')
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]


########## tags ##########

##### read only, cause tags are added from the admin page
class TagListView(generics.ListAPIView):
    queryset = Tag.objects.order_by('name', 'id')
    serializer_class = TagSerializer
