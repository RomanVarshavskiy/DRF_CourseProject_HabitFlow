from rest_framework import serializers
from rest_framework.serializers import ModelSerializer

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

    payments = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "phone",
            "tg_nick",
            "telegram_chat_id",
        )
        read_only_fields = ["email", "tg_nick", "telegram_chat_id"]

    # def get_payments(self, obj):
    #     """Возвращает список платежей пользователя."""
    #
    #     user_payments = obj.payment_set.all()
    #     return PaymentSerializer(user_payments, many=True).data
