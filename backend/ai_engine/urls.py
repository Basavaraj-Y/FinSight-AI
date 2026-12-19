from django.urls import path

from . import views

urlpatterns = [
    path("classify/", views.classify),
    path("detect-anomalies/", views.detect_anomalies),
    path("forecast/", views.forecast),
    path("model-metrics/", views.model_metrics),
]
