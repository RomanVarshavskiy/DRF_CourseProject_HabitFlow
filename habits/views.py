from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import Habit, HabitLog
from .paginators import HabitPagination
from .permissions import IsOwner
from .serializers import HabitLogSerializer, HabitSerializer


class HabitViewSet(viewsets.ModelViewSet):
    """ViewSet для CRUD операций с привычками пользователя."""

    serializer_class = HabitSerializer
    pagination_class = HabitPagination

    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    filterset_fields = ["is_public", "is_pleasant", "periodicity"]
    ordering_fields = ["time", "created_at", "periodicity"]
    ordering = ["-created_at"]
    search_fields = ["name", "action", "place"]

    def get_permissions(self):
        """Определяет права доступа в зависимости от действия."""
        if self.action in ["update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsOwner()]
        return [IsAuthenticated()]

    def get_queryset(self):
        """Возвращает привычки текущего пользователя."""
        return Habit.objects.filter(owner=self.request.user).order_by("-created_at")

    def perform_create(self, serializer):
        """Сохраняет привычку с текущим пользователем."""
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        """Отмечает привычку как выполненную."""
        habit = self.get_object()

        HabitLog.objects.create(user=request.user, habit=habit)

        return Response({"status": "habit completed"})


class PublicHabitListAPIView(generics.ListAPIView):
    """APIView для просмотра списка публичных привычек."""

    serializer_class = HabitSerializer
    permission_classes = [AllowAny]
    pagination_class = HabitPagination

    def get_queryset(self):
        """Возвращает список публичных привычек."""
        return Habit.objects.filter(is_public=True).order_by("-created_at")


class HabitLogViewSet(viewsets.ModelViewSet):
    """ViewSet для управления логами выполнения привычек."""

    serializer_class = HabitLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Возвращает логи текущего пользователя."""
        return HabitLog.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        """Создаёт лог выполнения привычки для текущего пользователя."""
        serializer.save(user=self.request.user)
