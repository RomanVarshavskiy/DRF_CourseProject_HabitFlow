from rest_framework import serializers

from users.models import User


class PublicUserSerializer(serializers.ModelSerializer):
    """Публичный сериализатор пользователя."""

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "phone",
        )


class PrivateUserSerializer(serializers.ModelSerializer):
    """Приватный сериализатор пользователя."""

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "phone",
            "tg_nick",
            "telegram_chat_id",
        )
