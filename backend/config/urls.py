from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health(_request):
    """Simple liveness check used in Phase 1 before API apps exist."""
    return JsonResponse({"status": "ok", "service": "finsight-ai"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/transactions/", include("transactions.urls")),
    path("api/ai/", include("ai_engine.urls")),
    path("api/budgets/", include("budgets.views")),
    path("api/analytics/", include("analytics.urls")),
    path("api/health/", health),
]
