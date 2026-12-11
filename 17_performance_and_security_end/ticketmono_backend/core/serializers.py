from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

User = get_user_model()


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ("username", "email", "password", "role")
        extra_kwargs = {
            "email": {"required": True},
            "role": {"required": False},
        }

    def validate_password(self, value):
        # Run the AUTH_PASSWORD_VALIDATORS from settings.py (too short, too
        # common, all numbers...). They only run automatically in Django's
        # own forms, so an API has to call them itself.
        validate_password(value)
        return make_password(value)

    def create(self, validated_data):
        return User.objects.create(**validated_data)
