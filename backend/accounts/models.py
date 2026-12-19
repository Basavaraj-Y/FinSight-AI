"""
Custom user model.

Why a custom user from day one: Django cannot easily switch AUTH_USER_MODEL
after the first migration. We store email as the login identifier because
personal finance apps typically use email, not a username handle.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    currency = models.CharField(max_length=3, default="INR")

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        db_table = "users"
        ordering = ["id"]

    def __str__(self):
        return self.email
