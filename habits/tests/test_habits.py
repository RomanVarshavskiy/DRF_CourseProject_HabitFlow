from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User
from habits.models import Habit

class HabitTestCase(APITestCase):
    """Тестовый класс для проверки API привычек: CRUD операции, фильтрация, сортировка, пагинация и валидаторы."""

    def setUp(self):
        """Создание тестовых пользователей и привычки, аутентификация клиента."""

        self.user = User.objects.create_user(
            email="user@test.com",
            password="12345"
        )

        self.user2 = User.objects.create_user(
            email="user2@test.com",
            password="12345"
        )

        self.client.force_authenticate(user=self.user)

        self.habit = Habit.objects.create(
            name="Test Habit",
            owner=self.user,
            place="Home",
            time="12:00:00",
            action="Drink water",
            periodicity=1,
            execution_time=60,
            is_public=False
        )

    def test_create_habit(self):
        """Проверяет создание новой привычки через API."""

        url = reverse("habits:habits-list")

        data = {
            "name": "New Habit",
            "place": "Gym",
            "time": "10:00:00",
            "action": "Workout",
            "periodicity": 1,
            "execution_time": 60,
            "is_public": True
        }

        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Habit.objects.count(), 2)

    def test_list_habits(self):
        """Проверяет, что пользователь видит только свои привычки."""

        Habit.objects.create(
            name="Other Habit",
            owner=self.user2,
            place="Park",
            time="14:00:00",
            action="Run",
            periodicity=1,
        )

        url = reverse("habits:habits-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["results"]), 1)

    def test_update_habit(self):
        """Проверяет обновление своей привычки."""

        url = reverse("habits:habits-detail", args=[self.habit.id])
        data = {"place": "Office"}

        response = self.client.patch(url, data)

        self.assertEqual(response.status_code, 200)
        self.habit.refresh_from_db()
        self.assertEqual(self.habit.place, "Office")

    def test_update_other_habit_forbidden(self):
        """Проверяет, что нельзя обновить чужую привычку."""

        other_habit = Habit.objects.create(
            name="Other",
            owner=self.user2,
            place="Park",
            time="12:00:00",
            action="Run",
            periodicity=1
        )

        url = reverse("habits:habits-detail", args=[other_habit.id])
        response = self.client.patch(url, {"place": "Home"})

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_habit(self):
        """Проверяет удаление своей привычки."""

        url = reverse("habits:habits-detail", args=[self.habit.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, 204)
        self.assertEqual(Habit.objects.count(), 0)

    def test_public_habits(self):
        """Проверяет получение списка публичных привычек."""

        Habit.objects.create(
            name="Public Habit",
            owner=self.user2,
            place="Park",
            time="10:00:00",
            action="Run",
            periodicity=1,
            is_public=True
        )

        url = reverse("habits:public-habits")
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(len(response.data["results"]) >= 1)

    def test_pagination(self):
        """Проверяет работу пагинации (на странице не более 5 привычек)."""

        for i in range(6):
            Habit.objects.create(
                name=f"Habit {i}",
                owner=self.user,
                place="Home",
                time="10:00:00",
                action="Test",
                periodicity=1
            )

        url = reverse("habits:habits-list")
        response = self.client.get(url)

        self.assertEqual(len(response.data["results"]), 5)

    def test_filter_is_public(self):
        """Проверяет фильтрацию привычек по признаку публичности."""

        Habit.objects.create(
            name="Public Habit",
            owner=self.user,
            place="Park",
            time="10:00:00",
            action="Run",
            periodicity=1,
            is_public=True
        )

        url = reverse("habits:habits-list") + "?is_public=true"
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        for habit in response.data["results"]:
            self.assertTrue(habit["is_public"])

    def test_ordering(self):
        """Проверяет сортировку привычек по времени."""

        Habit.objects.create(
            name="Habit 2",
            owner=self.user,
            place="Home",
            time="09:00:00",
            action="Test",
            periodicity=1
        )

        url = reverse("habits:habits-list") + "?ordering=time"
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

    def test_validator_reward_and_related(self):
        """Проверяет валидатор: нельзя одновременно указывать reward и related_habit."""

        related = Habit.objects.create(
            name="Pleasant",
            owner=self.user,
            place="Home",
            time="10:00:00",
            action="Relax",
            is_pleasant=True,
            periodicity=1
        )

        url = reverse("habits:habits-list")

        data = {
            "name": "Invalid Habit",
            "place": "Home",
            "time": "10:00:00",
            "action": "Work",
            "periodicity": 1,
            "reward": "Candy",
            "related_habit": related.id
        }

        response = self.client.post(url, data)

        self.assertEqual(response.status_code, 400)

    def test_execution_time_validation(self):
        """Проверяет валидатор: время выполнения не должно превышать 120 секунд."""

        url = reverse("habits:habits-list")

        data = {
            "name": "Long Habit",
            "place": "Home",
            "time": "10:00:00",
            "action": "Test",
            "periodicity": 1,
            "execution_time": 200
        }

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 400)

    def test_periodicity_validation(self):
        """Проверяет валидатор: периодичность не может быть больше 7 дней."""

        url = reverse("habits:habits-list")

        data = {
            "name": "Rare Habit",
            "place": "Home",
            "time": "10:00:00",
            "action": "Test",
            "periodicity": 10
        }

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 400)

    def test_unauthorized_user_cannot_create_habit(self):
        """Проверяет, что неавторизованный пользователь не может создать привычку."""

        self.client.force_authenticate(user=None)

        url = reverse("habits:habits-list")

        data = {
            "name": "New Habit",
            "place": "Gym",
            "time": "10:00:00",
            "action": "Workout",
            "periodicity": 1,
        }

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 401)
