from django.contrib.contenttypes.models import ContentType
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import filters, status
from rest_framework.exceptions import ValidationError
from rest_framework.generics import (CreateAPIView, DestroyAPIView, ListAPIView, RetrieveAPIView, UpdateAPIView,
                                     get_object_or_404)
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from habits.models import Habit
from users.models import User
from users.serializers import PrivateUserSerializer, PublicUserSerializer

from .permissions import IsSelfOrAdmin



@extend_schema(
    tags=["Пользователи"],
    description="Регистрация нового пользователя",
    responses={201: PublicUserSerializer},
)
class UserCreateAPIView(CreateAPIView):
    """Регистрация пользователя."""

    serializer_class = PublicUserSerializer
    queryset = User.objects.all()
    permission_classes = (AllowAny,)

    def perform_create(self, serializer):
        user = serializer.save(is_active=True)
        user.set_password(user.password)
        user.save()


@extend_schema(
    tags=["Пользователи"],
    description="Получение списка пользователей",
    responses={200: PublicUserSerializer(many=True)},
)
class UserListAPIView(ListAPIView):
    """Список пользователей."""

    queryset = User.objects.all()
    serializer_class = PublicUserSerializer


@extend_schema(
    tags=["Пользователи"],
)
@extend_schema_view(
    retrieve=extend_schema(
        description=(
            "Получение профиля пользователя. "
            "Владелец видит расширенную информацию, "
            "остальные — публичные данные."
        ),
        responses={
            200: PublicUserSerializer,
            401: OpenApiResponse(description="Неавторизован"),
            404: OpenApiResponse(description="Пользователь не найден"),
        },
    )
)
class UserRetrieveAPIView(RetrieveAPIView):
    """Просмотр профиля пользователя."""

    queryset = User.objects.all()

    def get_serializer_class(self):
        if self.request.user == self.get_object():
            return PrivateUserSerializer
        return PublicUserSerializer


@extend_schema(
    tags=["Пользователи"],
    description="Обновление профиля пользователя (только владелец или администратор)",
    responses={
        200: PrivateUserSerializer,
        403: OpenApiResponse(description="Нет прав доступа"),
    },
)
class UserUpdateAPIView(UpdateAPIView):
    """Обновление профиля пользователя."""

    queryset = User.objects.all()
    serializer_class = PrivateUserSerializer
    permission_classes = (IsSelfOrAdmin,)


@extend_schema(
    tags=["Пользователи"],
    description="Удаление пользователя (только владелец или администратор)",
    responses={
        204: OpenApiResponse(description="Пользователь удалён"),
        403: OpenApiResponse(description="Нет прав доступа"),
    },
)
class UserDestroyAPIView(DestroyAPIView):
    """Удаление пользователя."""

    queryset = User.objects.all()
    permission_classes = (IsSelfOrAdmin,)

