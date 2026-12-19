from django.contrib.auth import get_user_model
from django.test import TestCase

User = get_user_model()


class UserModelTests(TestCase):
    def test_create_user_with_email_login(self):
        user = User.objects.create_user(
            username="demo",
            email="demo@finsight.test",
            password="StrongPass123",
            full_name="Demo User",
        )
        self.assertEqual(user.currency, "INR")
        self.assertTrue(user.check_password("StrongPass123"))
        self.assertEqual(str(user), "demo@finsight.test")
