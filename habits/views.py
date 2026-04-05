from rest_framework import viewsets, generics
from rest_framework.permissions import IsAuthenticated, AllowAny
from habits.paginators import HabitPagination
from rest_framework.filters import OrderingFilter, SearchFilter
from django_filters.rest_framework import DjangoFilterBackend

from habits.models import Habit, HabitLog
from habits.serializers import HabitSerializer, HabitLogSerializer
from habits.permissions import IsOwner
from rest_framework.decorators import action
from rest_framework.response import Response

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
        if self.action == "create":
            return [IsAuthenticated()]
        if self.action in ["update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsOwner()]
        return [IsAuthenticated()]


    def get_queryset(self):
        """Показывает только привычки текущего пользователя"""
        queryset = Habit.objects.filter(owner=self.request.user)

        is_public = self.request.query_params.get("is_public")
        if is_public is not None:
            queryset = queryset.filter(is_public=is_public.lower() == "true")

        return queryset

    def perform_create(self, serializer):
        """Автоматически назначает владельца"""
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
        return Habit.objects.filter(is_public=True)


class PublicHabitViewSet(viewsets.ReadOnlyModelViewSet):
    """Только просмотр публичных привычек"""

    serializer_class = HabitSerializer
    permission_classes = [AllowAny]
    pagination_class = HabitPagination

    def get_queryset(self):
        return Habit.objects.filter(is_public=True)


class HabitLogViewSet(viewsets.ModelViewSet):
    serializer_class = HabitLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return HabitLog.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)