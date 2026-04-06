from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from .models import Reminder
from .telegram_service import send_telegram_message


@shared_task
def send_habit_reminders():
    """Отправка напоминаний о привычках в Telegram, для активных пользователей с учетом периодичности привычки."""
    now = timezone.now()

    start_time = (now - timedelta(minutes=1)).time()
    end_time = (now + timedelta(minutes=1)).time()

    reminders = Reminder.objects.filter(send_time__gte=start_time, send_time__lte=end_time, is_active=True)

    for reminder in reminders:
        habit = reminder.habit
        user = habit.owner

        if not user.telegram_chat_id:
            continue

        last_log = habit.logs.order_by("-completed_at").first()

        if last_log:
            days_passed = (now - last_log.completed_at).days
            if days_passed < habit.periodicity:
                continue

        message = f"Напоминание: {habit.action} в {habit.place}"

        send_telegram_message(user.telegram_chat_id, message)
