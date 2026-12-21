from django.urls import path

from . import views

app_name = "monitoring"

urlpatterns = [
    path("live/", views.live, name="live"),
    path("database/", views.database, name="database"),
    path("valkey/", views.valkey, name="valkey"),
    path("ready/", views.ready, name="ready"),
]
