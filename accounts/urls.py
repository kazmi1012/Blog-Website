from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from .import views
from .forms import loginForm
urlpatterns = [
    path('register/', views.register, name='register'),
    ##### we dont use this login and logout cause we use build in method
    # path('login/', views.auth_login, name='login'),
    # path('logout/', views.auth_logout,name='auth-logout'),
    path('login/', LoginView.as_view(template_name= 'accounts/login.html', authentication_form =loginForm, redirect_authenticated_user=True), name='login'),
    path('logout/',LogoutView.as_view(),name='auth-logout'),
]