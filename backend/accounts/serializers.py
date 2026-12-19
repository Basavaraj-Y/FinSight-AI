from uuid import uuid4

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import User


class ProfileSerializer(serializers.ModelSerializer):
    phone = serializers.RegexField(r"^\+?[0-9]{7,15}$", max_length=15,
                                   required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ("id", "email", "full_name", "phone", "currency")
        read_only_fields = ("id", "email", "currency")


class RegistrationSerializer(ProfileSerializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    class Meta(ProfileSerializer.Meta):
        fields = ProfileSerializer.Meta.fields + ("password",)
        read_only_fields = ("id", "currency")

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Email already registered.")
        return value.lower()

    def validate(self, attrs):
        candidate = User(email=attrs["email"], first_name=attrs.get("full_name", ""))
        try:
            validate_password(attrs["password"], candidate)
        except DjangoValidationError as error:
            raise serializers.ValidationError({"password": error.messages})
        return attrs

    def create(self, validated_data):
        # AbstractUser still requires a unique internal username.
        try:
            with transaction.atomic():
                return User.objects.create_user(username=uuid4().hex, **validated_data)
        except IntegrityError:
            # Concurrent registrations can pass validation before either commits.
            if User.objects.filter(email=validated_data["email"]).exists():
                raise serializers.ValidationError({"email": "Email already registered."})
            raise


class LoginSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        attrs["email"] = attrs["email"].strip().lower()
        return super().validate(attrs)


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(write_only=True)
