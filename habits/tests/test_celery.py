from django.test import TestCase
from unittest.mock import patch
from django.utils import timezone
from datetime import datetime, timedelta
from users.models import User
from habits.models import Habit, Reminder, HabitLog
from habits.tasks import send_habit_reminders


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

        # Привычка с Telegram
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

        # Привычка без Telegram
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

    @patch("habits.tasks.send_telegram_message")  # ✅ ВАЖНО
    def test_send_habit_reminders(self, mock_send_message):
        """Проверяет, что отправка происходит только для пользователей с Telegram."""

        send_habit_reminders()

        mock_send_message.assert_called_once_with(
            self.user_with_telegram.telegram_chat_id,
            f"Напоминание: {self.habit1.action} в {self.habit1.place}"
        )

    @patch("habits.tasks.send_telegram_message")
    def test_inactive_reminder_skipped(self, mock_send_message):
        """Неактивные напоминания не отправляются."""

        self.reminder1.is_active = False
        self.reminder1.save()

        send_habit_reminders()

        mock_send_message.assert_not_called()

    @patch("habits.tasks.send_telegram_message")
    def test_reminder_respects_periodicity(self, mock_send_message):
        """Если привычка выполнена недавно — напоминание не отправляется."""

        HabitLog.objects.create(
            user=self.user_with_telegram,
            habit=self.habit1,
            completed_at=timezone.now()
        )

        send_habit_reminders()

        mock_send_message.assert_not_called()

    @patch("habits.tasks.send_telegram_message")
    @patch("habits.tasks.timezone")
    def test_reminder_sends_if_old_log(self, mock_timezone, mock_send_message):
        """Если привычка выполнена давно — напоминание отправляется."""

        # фиксированное naive время
        naive_now = datetime(2024, 1, 1, 12, 0, 0)
        fixed_now = timezone.make_aware(naive_now)  # ✅ aware datetime

        # мок timezone.now() на fixed_now
        mock_timezone.now.return_value = fixed_now

        # обновляем reminder под фиксированное время
        self.reminder1.send_time = fixed_now.time()
        self.reminder1.save()

        # старый лог
        HabitLog.objects.create(
            user=self.user_with_telegram,
            habit=self.habit1,
            completed_at=fixed_now - timedelta(days=10)  # тоже aware
        )

        send_habit_reminders()

        mock_send_message.assert_called_once_with(
            self.user_with_telegram.telegram_chat_id,
            f"Напоминание: {self.habit1.action} в {self.habit1.place}"
        )
