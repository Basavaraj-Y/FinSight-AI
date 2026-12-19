from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User


class AuthTests(APITestCase):
    credentials = {"email": "Demo@example.test", "password": "Purple!Maple9285"}

    def post(self, route, **data):
        return self.client.post(f"/api/auth/{route}/", data, format="json")

    def login(self):
        response = self.post("register", **self.credentials, full_name="Demo", is_staff=True)
        self.assertEqual(response.status_code, 201, response.data)
        self.assertNotIn("password", response.data)
        user = User.objects.get(email="demo@example.test")
        self.assertTrue(user.check_password(self.credentials["password"]))
        self.assertFalse(user.is_staff)
        login = self.post("login", **self.credentials)
        self.assertEqual(login.status_code, 200, login.data)
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + login.data["access"])
        return login.data["refresh"]

    def test_session(self):
        refresh = self.login()
        self.assertEqual(self.client.get("/api/auth/profile/").data["full_name"], "Demo")
        self.assertIn("access", self.post("refresh", refresh=refresh).data)
        self.assertEqual(self.post("logout", refresh=refresh).status_code, 204)
        self.client.credentials()
        self.assertEqual(self.post("refresh", refresh=refresh).status_code, 401)

    def test_invalid_registration_and_login(self):
        for overrides in [{"password": "123"}, {"email": "bad"}, {"phone": "abc"}]:
            response = self.post("register", **(self.credentials | overrides))
            self.assertEqual(response.status_code, 400)
        self.assertFalse(User.objects.exists())
        self.login()
        duplicate = self.credentials | {"email": "demo@example.test"}
        self.assertEqual(self.post("register", **duplicate).status_code, 400)
        bad = self.credentials | {"password": "wrong"}
        self.assertEqual(self.post("login", **bad).status_code, 401)

    def test_private_routes(self):
        self.assertEqual(self.client.get("/api/auth/profile/").status_code, 401)
        self.assertEqual(self.post("logout").status_code, 401)
        self.client.credentials(HTTP_AUTHORIZATION="Bearer invalid")
        self.assertEqual(self.client.get("/api/auth/profile/").status_code, 401)

    def test_profile_and_logout_are_scoped_to_caller(self):
        self.login()
        other = User.objects.create_user(username="other", email="other@example.test")
        token = str(RefreshToken.for_user(other))
        for value in [None, "bad", token]:
            self.assertEqual(self.post("logout", refresh=value).status_code, 400)
        self.assertEqual(self.post("refresh", refresh=token).status_code, 200)
        changes = {"id": other.pk, "email": other.email, "full_name": "Updated",
                   "phone": "+919876543210", "currency": "USD", "is_staff": True}
        response = self.client.patch("/api/auth/profile/", changes, format="json")
        self.assertEqual(response.status_code, 200)
        user = User.objects.get(email="demo@example.test")
        self.assertEqual(user.full_name, "Updated")
        self.assertEqual(user.phone, changes["phone"])
        self.assertEqual(user.currency, "INR")
        self.assertFalse(user.is_staff)
        other.refresh_from_db()
        self.assertEqual(other.full_name, "")
