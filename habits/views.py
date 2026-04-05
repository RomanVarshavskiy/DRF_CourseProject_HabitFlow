from rest_framework import viewsets, generics
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.decorators import action
from rest_framework.response import Response

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter, SearchFilter

from .models import Habit, HabitLog
from .serializers import HabitSerializer, HabitLogSerializer
from .paginators import HabitPagination
from .permissions import IsOwner


class HabitViewSet(viewsets.ModelViewSet):
    """CRUD для привычек пользователя"""

    serializer_class = HabitSerializer
    pagination_class = HabitPagination

    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    filterset_fields = ["is_public", "is_pleasant", "periodicity"]
    ordering_fields = ["time", "created_at", "periodicity"]
    ordering = ["-created_at"]
    search_fields = ["name", "action", "place"]

    def get_permissions(self):
        if self.action in ["update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsOwner()]
        return [IsAuthenticated()]

    def get_queryset(self):
        """Только привычки текущего пользователя"""
        return Habit.objects.filter(owner=self.request.user).order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        habit = self.get_object()

        HabitLog.objects.create(
            user=request.user,
            habit=habit
        )

        return Response({"status": "habit completed"})


class PublicHabitListAPIView(generics.ListAPIView):
    """Список публичных привычек"""

    serializer_class = HabitSerializer
    permission_classes = [AllowAny]
    pagination_class = HabitPagination

    def get_queryset(self):
        return Habit.objects.filter(is_public=True).order_by("-created_at")


class HabitLogViewSet(viewsets.ModelViewSet):
    """CRUD логов привычек"""

    serializer_class = HabitLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return HabitLog.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

