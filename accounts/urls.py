from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import LoginForm

urlpatterns = [
    path("", views.home, name="home"),
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="accounts/login.html", authentication_form=LoginForm),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("gestione/", views.manager_area, name="manager_area"),
    path("amministrazione/utenti/", views.user_list, name="user_list"),
    path("amministrazione/utenti/nuovo/", views.user_create, name="user_create"),
    path("amministrazione/utenti/<int:pk>/modifica/", views.user_update, name="user_update"),
    path("amministrazione/utenti/<int:pk>/password/", views.user_password, name="user_password"),
]
