from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.contenttypes.models import ContentType
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

# from materials.models import Course, Lesson
from users.models import User


class UserTestCase(APITestCase):
    """Тесты для API пользователей: создание, получение, обновление, удаление и права доступа."""

    def setUp(self) -> None:
        """Создаёт тестового пользователя и аутентифицирует клиента."""

        self.user = User.objects.create(email="student@example.com")
        self.client.force_authenticate(user=self.user)

    def test_user_retrieve_owner(self):
        """Проверяет, что пользователь может получить свой профиль (PrivateUserSerializer)."""

        url = reverse("users:user-profile", args=(self.user.pk,))
        response = self.client.get(url)
        data = response.json()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(data.get("email"), self.user.email)

    def test_user_retrieve_other_user_public(self):
        """Проверяет, что пользователь получает публичные данные чужого профиля (PublicUserSerializer)."""

        other_user = User.objects.create(email="other@example.com")

        url = reverse("users:user-profile", args=(other_user.pk,))
        response = self.client.get(url)
        data = response.json()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(data.get("email"), other_user.email)
        self.assertNotIn("payments", data)

    def test_user_retrieve_unauthenticated(self):
        """Проверяет, что неавторизованный пользователь получает 401 при попытке получить профиль."""

        self.client.force_authenticate(user=None)

        url = reverse("users:user-profile", args=(self.user.pk,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_create(self):
        """Проверяет создание нового пользователя через API."""

        url = reverse("users:register")
        data = {"email": "test@example.com"}
        response = self.client.post(url, data=data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.all().count(), 2)

    def test_user_create_without_email(self):
        """Проверяет валидацию при попытке создать пользователя без email."""

        url = reverse("users:register")
        data = {"email": []}
        response = self.client.post(url, data=data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(User.objects.all().count(), 1)

    def test_user_update(self):
        """Проверяет, что пользователь может обновить свой профиль."""

        url = reverse("users:user-update", args=(self.user.pk,))
        data = {"phone": "123456789"}
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()

        self.assertEqual(self.user.phone, "123456789")

    def test_user_update_other_forbidden(self):
        """Проверяет, что пользователь не может обновить чужой профиль (403 Forbidden)."""

        other_user = User.objects.create(email="other@example.com")

        url = reverse("users:user-update", args=(other_user.pk,))
        data = {"phone": "99999999"}
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_user_delete(self):
        """Проверяет, что пользователь может удалить свой профиль."""

        url = reverse("users:user-delete", args=(self.user.pk,))
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(User.objects.all().count(), 0)

    def test_user_delete_other_forbidden(self):
        """Проверяет, что пользователь не может удалить чужой профиль (403 Forbidden)."""

        other_user = User.objects.create(email="other@example.com")
        url = reverse("users:user-delete", args=(other_user.pk,))
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_user_list(self):
        """Проверяет получение списка пользователей через API."""

        url = reverse("users:users-list")
        response = self.client.get(url)
        data = response.json()
        result = [
            {
                "id": self.user.pk,
                "email": self.user.email,
                "phone": self.user.phone,
            },
        ]

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(data, result)


def test_user_login(self):
    """Проверяет авторизацию пользователя и получение JWT токена."""

    self.user.set_password("12345")
    self.user.save()

    url = reverse("users:login")
    data = {
        "email": "student@example.com",
        "password": "12345"
    }

    response = self.client.post(url, data)
    self.assertEqual(response.status_code, status.HTTP_200_OK)
    self.assertIn("access", response.data)
    self.assertIn("refresh", response.data)

def test_token_refresh(self):
    """Проверяет обновление access токена."""

    self.user.set_password("12345")
    self.user.save()

    login_url = reverse("users:login")
    response = self.client.post(login_url, {
        "email": "student@example.com",
        "password": "12345"
    })

    refresh = response.data["refresh"]

    refresh_url = reverse("users:token_refresh")
    response = self.client.post(refresh_url, {"refresh": refresh})

    self.assertEqual(response.status_code, status.HTTP_200_OK)
    self.assertIn("access", response.data)

def test_user_list_unauthorized(self):
    """Неавторизованный пользователь не может получить список пользователей."""

    self.client.force_authenticate(user=None)
    url = reverse("users:users-list")
    response = self.client.get(url)

    self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

def test_password_is_hashed(self):
    """Проверяет, что пароль сохраняется в хэшированном виде."""

    url = reverse("users:register")
    data = {
        "email": "hash@example.com",
        "password": "12345"
    }

    self.client.post(url, data)

    user = User.objects.get(email="hash@example.com")
    self.assertNotEqual(user.password, "12345")
    self.assertTrue(user.check_password("12345"))
