"""Opt-in Chrome integration suite running only on Django's isolated test DB."""
import os
import subprocess

from django.conf import settings
from django.test import LiveServerTestCase, override_settings


@override_settings(CORS_ALLOWED_ORIGINS=["http://127.0.0.1:5197"])
class BrowserFlow(LiveServerTestCase):
    host = "127.0.0.1"

    def test_browser(self):
        subprocess.run(
            ["node", "tests/live.mjs"],
            cwd=settings.PROJECT_ROOT / "frontend",
            env={**os.environ, "VITE_API_BASE_URL": self.live_server_url + "/api"},
            check=True, timeout=120,
        )
