from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import UserCreateForm, UserPasswordForm, UserUpdateForm
from .models import User
from .permissions import role_required


@login_required
def home(request):
    return render(request, "accounts/home.html")


@role_required(User.Role.MANAGER)
def manager_area(request):
    return render(request, "accounts/manager_area.html")


@role_required(User.Role.ADMIN)
def user_list(request):
    # n_assets: quanti beni ha in carico ciascun utente
    users = User.objects.annotate(n_assets=Count("held_assets")).order_by("username")
    return render(request, "accounts/user_list.html", {"users": users})


@role_required(User.Role.ADMIN)
def user_create(request):
    if request.method == "POST":
        form = UserCreateForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"Utente «{user.username}» creato.")
            return redirect("user_list")
    else:
        form = UserCreateForm()
    return render(
        request,
        "assets/asset_form.html",
        {"form": form, "title": "Nuovo utente", "cancel_url": reverse("user_list")},
    )


@role_required(User.Role.ADMIN)
def user_update(request, pk):
    target = get_object_or_404(User, pk=pk)
    is_self = target.pk == request.user.pk
    if request.method == "POST":
        form = UserUpdateForm(request.POST, instance=target, is_self=is_self)
        if form.is_valid():
            # Non si disattiva chi ha ancora beni in carico
            if not is_self and not form.cleaned_data["is_active"] and target.held_assets.exists():
                form.add_error("is_active", "L'utente ha beni in carico: falli restituire prima.")
            else:
                form.save()
                messages.success(request, f"Utente «{target.username}» aggiornato.")
                return redirect("user_list")
    else:
        form = UserUpdateForm(instance=target, is_self=is_self)
    return render(
        request,
        "assets/asset_form.html",
        {
            "form": form,
            "title": f"Modifica utente {target.username}",
            "cancel_url": reverse("user_list"),
        },
    )


@role_required(User.Role.ADMIN)
def user_password(request, pk):
    target = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        form = UserPasswordForm(target, request.POST)
        if form.is_valid():
            form.save()
            # Se cambi la tua password, Django ti disconnetterebbe: questa riga lo evita
            if target.pk == request.user.pk:
                update_session_auth_hash(request, target)
            messages.success(request, f"Password di «{target.username}» reimpostata.")
            return redirect("user_list")
    else:
        form = UserPasswordForm(target)
    return render(
        request,
        "assets/asset_form.html",
        {
            "form": form,
            "title": f"Nuova password per {target.username}",
            "cancel_url": reverse("user_list"),
        },
    )