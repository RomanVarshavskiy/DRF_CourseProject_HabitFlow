from unittest.mock import patch
from django.test import TestCase
from django.utils import timezone
from datetime import time

from habits.models import Habit, Reminder
from habits.tasks import send_habit_reminders
from users.models import User

class SendHabitRemindersTaskTestCase(TestCase):
    """Тестирование Celery задачи send_habit_reminders."""

    def setUp(self):
        """Создаёт пользователей, привычки и напоминания."""
        self.user_with_telegram = User.objects.create(
            email="tg_user@test.com",
            telegram_chat_id="123456789"
        )

        self.user_without_telegram = User.objects.create(
            email="no_tg_user@test.com"
        )

        # Приятная привычка
        self.habit1 = Habit.objects.create(
            name="Habit 1",
            owner=self.user_with_telegram,
            place="Home",
            time="12:00:00",
            action="Drink water",
            periodicity=1,
        )

        # Напоминание активное
        self.reminder1 = Reminder.objects.create(
            habit=self.habit1,
            send_time=timezone.now().time().replace(second=0, microsecond=0),
            is_active=True
        )

        # Напоминание для пользователя без telegram
        self.habit2 = Habit.objects.create(
            name="Habit 2",
            owner=self.user_without_telegram,
            place="Office",
            time="12:00:00",
            action="Work",
            periodicity=1,
        )

        self.reminder2 = Reminder.objects.create(
            habit=self.habit2,
            send_time=timezone.now().time().replace(second=0, microsecond=0),
            is_active=True
        )

    @patch("habits.telegram_service.send_telegram_message")
    def test_send_habit_reminders(self, mock_send_message):
        """
        Проверяет, что функция send_habit_reminders вызывает отправку сообщений
        только для пользователей с telegram_chat_id.
        """
        send_habit_reminders()

        # Проверяем вызовы
        mock_send_message.assert_called_once_with(
            self.user_with_telegram.telegram_chat_id,
            f"Напоминание: {self.habit1.action} в {self.habit1.place}"
        )

    @patch("habits.telegram_service.send_telegram_message")
    def test_inactive_reminder_skipped(self, mock_send_message):
        """
        Проверяет, что неактивные напоминания не отправляют сообщения.
        """
        self.reminder1.is_active = False
        self.reminder1.save()

        send_habit_reminders()
        mock_send_message.assert_not_called()

    @patch("habits.telegram_service.send_telegram_message")
    def test_reminder_respects_periodicity(self, mock_send_message):
        """
        Проверка, что напоминание не отправляется, если привычка уже выполнена недавно.
        """
        from django.utils.timezone import now
        from habits.tasks import send_habit_reminders as original_task

        self.habit1.logs.create(user=self.user_with_telegram, habit=self.habit1, completed_at=now())

        with patch("habits.tasks.timezone") as mock_timezone:
            mock_timezone.now.return_value = timezone.now()
            original_task()

        mock_send_message.assert_not_called()

