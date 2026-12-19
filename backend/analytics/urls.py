from django.urls import path

from . import views

urlpatterns = [
    path("summary/", views.summary),
    path("monthly/", views.monthly),
    path("categories/", views.categories),
    path("insights/", views.insights),
]
