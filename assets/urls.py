from django.urls import path

from . import admin_views, views

urlpatterns = [
    path("beni/", views.asset_list, name="asset_list"),
    path("beni/nuovo/", views.asset_create, name="asset_create"),
    path("beni/<int:pk>/", views.asset_detail, name="asset_detail"),
    path("beni/<int:pk>/modifica/", views.asset_update, name="asset_update"),
    path("beni/<int:pk>/dismetti/", views.asset_retire, name="asset_retire"),
    path("beni/<int:pk>/prendi/", views.asset_checkout, name="asset_checkout"),
    path("beni/<int:pk>/restituisci/", views.asset_return, name="asset_return"),
    path("beni/<int:pk>/sposta/", views.asset_move, name="asset_move"),
    path("amministrazione/", admin_views.admin_dashboard, name="admin_area"),
    path("amministrazione/catalogo/<str:kind>/", admin_views.catalog_list, name="catalog_list"),
    path("amministrazione/catalogo/<str:kind>/nuovo/", admin_views.catalog_create, name="catalog_create"),
    path(
        "amministrazione/catalogo/<str:kind>/<int:pk>/modifica/",
        admin_views.catalog_update,
        name="catalog_update",
    ),
    path(
        "amministrazione/catalogo/<str:kind>/<int:pk>/elimina/",
        admin_views.catalog_delete,
        name="catalog_delete",
    ),
]
