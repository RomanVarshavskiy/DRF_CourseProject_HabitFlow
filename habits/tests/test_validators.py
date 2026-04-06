from django.test import TestCase
from rest_framework.serializers import ValidationError

from habits.models import Habit
from habits.validators import (validate_execution_time, validate_periodicity, validate_pleasant_habit,
                               validate_related_habit, validate_reward_and_related)
from users.models import User


class ValidatorsTestCase(TestCase):
    """Тесты валидаторов модели Habit."""

    def setUp(self):
        """Создаёт пользователя и привычки для тестов."""
        self.user = User.objects.create(email="test@test.com")

        self.pleasant_habit = Habit.objects.create(
            name="Pleasant Habit",
            owner=self.user,
            place="Home",
            time="10:00:00",
            action="Relax",
            is_pleasant=True,
            periodicity=1,
        )

        self.not_pleasant_habit = Habit.objects.create(
            name="Not Pleasant Habit",
            owner=self.user,
            place="Home",
            time="11:00:00",
            action="Work",
            is_pleasant=False,
            periodicity=1,
        )

    def test_reward_and_related_invalid(self):
        """Нельзя одновременно указывать reward и related_habit."""
        with self.assertRaises(ValidationError):
            validate_reward_and_related("Candy", self.pleasant_habit)

    def test_reward_and_related_valid(self):
        """Можно указывать только одно из полей."""
        # Только reward
        validate_reward_and_related("Candy", None)

        # Только related_habit
        validate_reward_and_related(None, self.pleasant_habit)

    def test_related_habit_not_pleasant(self):
        """Связанная привычка должна быть приятной."""
        with self.assertRaises(ValidationError):
            validate_related_habit(self.not_pleasant_habit)

    def test_related_habit_valid(self):
        """Связанная привычка может быть приятной."""
        validate_related_habit(self.pleasant_habit)

    def test_pleasant_habit_with_reward(self):
        """У приятной привычки не может быть reward."""
        with self.assertRaises(ValidationError):
            validate_pleasant_habit(True, "Candy", None)

    def test_pleasant_habit_with_related(self):
        """У приятной привычки не может быть связанной привычки."""
        with self.assertRaises(ValidationError):
            validate_pleasant_habit(True, None, self.pleasant_habit)

    def test_pleasant_habit_valid(self):
        """Приятная привычка без reward и related_habit валидна."""
        validate_pleasant_habit(True, None, None)

    def test_execution_time_invalid(self):
        """Время выполнения не должно превышать 120 секунд."""
        with self.assertRaises(ValidationError):
            validate_execution_time(200)

    def test_execution_time_valid(self):
        """Допустимое время выполнения."""
        validate_execution_time(60)

    def test_periodicity_invalid(self):
        """Периодичность не должна быть больше 7 дней."""
        with self.assertRaises(ValidationError):
            validate_periodicity(10)

    def test_periodicity_valid(self):
        """Допустимая периодичность."""
        validate_periodicity(1)
        validate_periodicity(7)

    def test_execution_time_none(self):
        """execution_time может быть пустым."""
        validate_execution_time(None)
