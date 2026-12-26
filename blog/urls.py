"""
URL configuration for blog project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from posts import views
from django.conf.urls.static import static
from django.conf import settings



urlpatterns = [
    path('admin/', admin.site.urls),
    # path('post'/, views.post), # this is the same as the code below but it is directly importing the urls from post without using 
    
    path('', include('posts.urls')),
    # path('<int:id>/', views.id_redirect),
    path('accounts/', include('accounts.urls')),
    path('api/', include('api.urls')),  ##### NEW: all the API urls start with /api/


    # path('users/',include('django.contrib.auth.urls')) ###// maybe defult urls for login and logout 
    
    # path('<str:value>/', views.id_redirect),    we use this if we want to search by id and tittle both but we have to change the code in views.py file also
]+ static(settings.MEDIA_URL,document_root = settings.MEDIA_ROOT)

admin.site.site_header = "My Blog"
admin.site.index_title = "My Blog Admin"    