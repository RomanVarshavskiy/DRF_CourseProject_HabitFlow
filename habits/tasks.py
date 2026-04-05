import logging
from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from habits.models import Reminder
from habits.telegram_service import send_telegram_message

logger = logging.getLogger(__name__)


@shared_task
def send_habit_reminders():
    """Отправляет напоминания о привычках пользователям в Telegram."""

    now = timezone.now()

    start_time = now.time().replace(second=0, microsecond=0)
    end_time = (now + timedelta(minutes=1)).time()

    reminders = Reminder.objects.filter(
        send_time__gte=start_time,
        send_time__lt=end_time,
        is_active=True
    )

    for reminder in reminders:
        habit = reminder.habit
        user = habit.owner

        # Проверка периодичности выполнения привычки
        last_log = habit.logs.order_by("-completed_at").first()

        if last_log:
            days_passed = (now - last_log.completed_at).days
            if days_passed < habit.periodicity:
                continue

        if user and user.telegram_chat_id:
            try:
                send_telegram_message(
                    user.telegram_chat_id,
                    f"Напоминание: {habit.action} в {habit.place}"
                )
                logger.info(f"Reminder sent to {user.email}")

            except Exception as e:
                logger.error(f"Error sending reminder: {e}")
