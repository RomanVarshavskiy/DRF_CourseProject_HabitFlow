from rest_framework import serializers

from habits.models import Habit, HabitLog
from habits.validators import (validate_execution_time, validate_periodicity, validate_pleasant_habit,
                               validate_related_habit, validate_reward_and_related)


class HabitSerializer(serializers.ModelSerializer):
    """Сериализатор для модели привычки с валидацией бизнес-логики."""

    class Meta:
        model = Habit
        fields = "__all__"
        read_only_fields = ("owner", "created_at")

    def validate_execution_time(self, value):
        """Проверка времени выполнения привычки."""
        return validate_execution_time(value)

    def validate_periodicity(self, value):
        """Проверка периодичности выполнения привычки."""
        return validate_periodicity(value)

    def validate(self, data):
        """Комплексная проверка связанных полей привычки."""
        reward = data.get("reward", self.instance.reward if self.instance else None)

        related_habit = data.get("related_habit", self.instance.related_habit if self.instance else None)

        is_pleasant = data.get("is_pleasant", self.instance.is_pleasant if self.instance else False)

        validate_reward_and_related(reward, related_habit)
        validate_related_habit(related_habit)
        validate_pleasant_habit(is_pleasant, reward, related_habit)

        return data


class HabitLogSerializer(serializers.ModelSerializer):
    """Сериализатор для логов выполнения привычек."""

    class Meta:
        model = HabitLog
        fields = "__all__"
        read_only_fields = ("user", "completed_at")
