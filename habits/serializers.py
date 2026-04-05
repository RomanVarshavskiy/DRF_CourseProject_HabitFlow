from rest_framework import serializers
from habits.models import Habit, HabitLog
from .validators import (
    validate_reward_and_related,
    validate_related_habit,
    validate_pleasant_habit,
    validate_execution_time,
    validate_periodicity,
)


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = "__all__"
        read_only_fields = ("owner", "created_at")

    def validate(self, data):
        reward = data.get("reward")
        related_habit = data.get("related_habit")
        is_pleasant = data.get("is_pleasant")
        execution_time = data.get("execution_time")
        periodicity = data.get("periodicity")

        validate_reward_and_related(reward, related_habit)
        validate_related_habit(related_habit)
        validate_pleasant_habit(is_pleasant, reward, related_habit)
        validate_execution_time(execution_time)
        validate_periodicity(periodicity)

        return data

class HabitLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = HabitLog
        fields = "__all__"
        read_only_fields = ("user", "completed_at")
