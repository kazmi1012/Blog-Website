from django.urls import path

from . import views

##### the names start with api- so they dont mix with the website urls like 'login' and 'post'
urlpatterns = [
    path('auth/register/', views.RegisterView.as_view(), name='api-register'),
    path('auth/login/', views.LoginView.as_view(), name='api-login'),
    path('auth/logout/', views.LogoutView.as_view(), name='api-logout'),

    path('posts/', views.PostListCreateView.as_view(), name='api-posts'),
    path('posts/<int:pk>/', views.PostDetailView.as_view(), name='api-post'),
    path('posts/<int:pk>/comments/', views.CommentListCreateView.as_view(), name='api-comments'),
    path('comments/<int:pk>/', views.CommentDetailView.as_view(), name='api-comment'),
    path('tags/', views.TagListView.as_view(), name='api-tags'),
]
