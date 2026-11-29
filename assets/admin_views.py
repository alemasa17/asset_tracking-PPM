from django.contrib import messages
from django.db.models import Count, ProtectedError, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import User
from accounts.permissions import role_required

from .forms import CategoryForm, LocationForm
from .models import Asset, Category, Location, Movement


@role_required(User.Role.ADMIN)
def admin_dashboard(request):
    # Quanti beni per stato: un dizionario {valore: numero}
    counts = {
        row["status"]: row["n"]
        for row in Asset.objects.values("status").annotate(n=Count("id"))
    }
    status_cards = [(label, counts.get(value, 0), value) for value, label in Asset.Status.choices]

    role_counts = {
        row["role"]: row["n"]
        for row in User.objects.values("role").annotate(n=Count("id"))
    }
    role_rows = [(label, role_counts.get(value, 0)) for value, label in User.Role.choices]

    locations = Location.objects.annotate(n=Count("assets")).order_by("-n", "name")
    categories = Category.objects.annotate(n=Count("assets")).order_by("-n", "name")

    # Beni in uso: da quando li ha presi l'ultimo responsabile (ultima presa in carico)
    in_use = []
    for asset in Asset.objects.filter(status=Asset.Status.IN_USE).select_related("holder", "location"):
        since = (
            asset.movements.filter(action=Movement.Action.CHECKED_OUT)
            .values_list("timestamp", flat=True)
            .first()
        )
        in_use.append({"asset": asset, "since": since})
    # Dal più vecchio al più recente; chi non ha data finisce in fondo
    in_use.sort(key=lambda row: row["since"] or timezone.now())

    recent = Movement.objects.select_related("asset", "user", "from_location", "to_location")[:10]
    return render(
        request,
        "assets/admin_dashboard.html",
        {
            "status_cards": status_cards,
            "role_rows": role_rows,
            "locations": locations,
            "categories": categories,
            "in_use": in_use[:5],
            "recent": recent,
        },
    )


# Un elemento si può eliminare solo se nessuno lo usa: ogni funzione restituisce
# il motivo del blocco, oppure None se si può eliminare
def _category_blocker(category):
    n = category.assets.count()
    return f"ha {n} beni" if n else None


def _location_blocker(location):
    n = location.assets.count()
    if n:
        return f"ha {n} beni"
    if Movement.objects.filter(Q(from_location=location) | Q(to_location=location)).exists():
        return "compare nello storico dei movimenti"
    return None


# Categorie e luoghi si gestiscono nello stesso modo: una tabella di impostazioni,
# indicizzata dalla parola che compare nell'indirizzo
CATALOGS = {
    "categorie": {
        "model": Category,
        "form": CategoryForm,
        "title": "Categorie",
        "new_title": "Nuova categoria",
        "edit_title": "Modifica categoria",
        "created": "Categoria creata.",
        "updated": "Categoria modificata.",
        "deleted": "Categoria eliminata.",
        "blocker": _category_blocker,
    },
    "luoghi": {
        "model": Location,
        "form": LocationForm,
        "title": "Luoghi",
        "new_title": "Nuovo luogo",
        "edit_title": "Modifica luogo",
        "created": "Luogo creato.",
        "updated": "Luogo modificato.",
        "deleted": "Luogo eliminato.",
        "blocker": _location_blocker,
    },
}


def _config(kind):
    config = CATALOGS.get(kind)
    if config is None:
        raise Http404
    return config


@role_required(User.Role.ADMIN)
def catalog_list(request, kind):
    config = _config(kind)
    items = config["model"].objects.annotate(n_assets=Count("assets"))
    return render(
        request,
        "assets/catalog_list.html",
        {"kind": kind, "config": config, "items": items},
    )


@role_required(User.Role.ADMIN)
def catalog_create(request, kind):
    config = _config(kind)
    if request.method == "POST":
        form = config["form"](request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, config["created"])
            return redirect("catalog_list", kind=kind)
    else:
        form = config["form"]()
    return render(
        request,
        "assets/asset_form.html",
        {"form": form, "title": config["new_title"], "cancel_url": reverse("catalog_list", args=[kind])},
    )


@role_required(User.Role.ADMIN)
def catalog_update(request, kind, pk):
    config = _config(kind)
    obj = get_object_or_404(config["model"], pk=pk)
    if request.method == "POST":
        form = config["form"](request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, config["updated"])
            return redirect("catalog_list", kind=kind)
    else:
        form = config["form"](instance=obj)
    return render(
        request,
        "assets/asset_form.html",
        {
            "form": form,
            "title": f"{config['edit_title']}: {obj.name}",
            "cancel_url": reverse("catalog_list", args=[kind]),
        },
    )


@role_required(User.Role.ADMIN)
@require_POST
def catalog_delete(request, kind, pk):
    config = _config(kind)
    obj = get_object_or_404(config["model"], pk=pk)
    reason = config["blocker"](obj)
    if reason:
        messages.warning(request, f"«{obj.name}» non si può eliminare: {reason}.")
    else:
        try:
            obj.delete()
        except ProtectedError:
            # Rete di sicurezza: qualcuno ha usato l'elemento un istante fa
            messages.warning(request, f"«{obj.name}» non si può eliminare: è in uso.")
        else:
            messages.success(request, config["deleted"])
    return redirect("catalog_list", kind=kind)