from django.shortcuts import render
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.contrib.auth import login, logout
from .forms import RegisterForm, loginForm


def register(request):
    # Already logged in? No need to register again.
    if request.user.is_authenticated:
        return HttpResponseRedirect(reverse('home'))

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return HttpResponseRedirect(reverse('login'))
    else:
        form = RegisterForm()

    # On GET, or on invalid POST (form errors are shown)
    return render(request, 'accounts/register.html', {'form': form})


def auth_login(request):
    # Already logged in? Go to home instead of showing the login page.
    if request.user.is_authenticated:
        return HttpResponseRedirect(reverse('home'))

    if request.method == "POST":
        form = loginForm(request=request, data=request.POST)
        if form.is_valid():
            # AuthenticationForm already checked the username/password
            login(request, form.get_user())
            return HttpResponseRedirect(reverse('home'))
    else:
        form = loginForm()

    # On GET, or wrong credentials (form shows the error)
    return render(request, 'accounts/login.html', {'form': form})


def auth_logout(request):
    logout(request)
    return HttpResponseRedirect('/accounts/login')