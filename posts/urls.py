from django.urls import path
from . import views

urlpatterns = [

    # path('', views.home, name='home'),
    path('', views.HomeView.as_view(), name='home'),
    # path('<int:id>/', views.post, name='post'),
    path('<int:pk>/', views.PostView.as_view(), name='post'),
    # path('<str:value>/', views.post, name='post'),    we use this if we want to search by id and title both but we have to change the code in views.py file also
    ##### NEW: create, edit and delete a post
    path('new/', views.PostCreateView.as_view(), name='post-create'),
    path('<int:pk>/edit/', views.PostUpdateView.as_view(), name='post-edit'),
    path('<int:pk>/delete/', views.PostDeleteView.as_view(), name='post-delete'),
    path('tags/<int:id>/', views.Tags, name='tag'),
    path('category/<int:id>/', views.category_posts, name='category'),
    path('all-tags/', views.all_tags, name='all-tags'),
    # path('search/', views.search, name='search'),
    path('search/', views.SearchView.as_view(), name='search'),
]