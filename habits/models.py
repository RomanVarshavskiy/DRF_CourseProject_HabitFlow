from django.db import models

from users.models import User


class Habit(models.Model):
    """Модель привычки."""

    name = models.CharField(max_length=255, unique=True, verbose_name="name", help_text="Название привычки")
    owner = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=False, verbose_name="owner")

    place = models.CharField(max_length=255, verbose_name="place", help_text="место, в котором необходимо выполнять привычку")
    time = models.TimeField(verbose_name="time", help_text="время, когда необходимо выполнять привычку")

    action = models.CharField(max_length=255, verbose_name="action", help_text="действие, которое представляет собой привычка")
    is_pleasant = models.BooleanField(default=False, verbose_name="is_pleasant", help_text="Признак приятной привычки")

    related_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="related_habit",
        help_text="Связанная привычка"
    )
    periodicity = models.PositiveIntegerField(default=1, verbose_name="periodicity", help_text="периодичность выполнения")

    reward = models.CharField(max_length=255, null=True, blank=True, verbose_name="reward", help_text="Вознаграждение")

    execution_time = models.PositiveIntegerField(null=True, blank=True, verbose_name="execution_time", help_text="Время на выполнение")

    is_public = models.BooleanField(default=False, verbose_name="is_public", help_text="Признак публичности")

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="created_at")

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"

    def __str__(self):
        return self.name


class HabitLog(models.Model):
    """Модель фиксации выполнения привычки"""

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    habit = models.ForeignKey(
        Habit,
        on_delete=models.CASCADE,
        related_name="logs"
    )

    completed_at = models.DateTimeField(auto_now_add=True)



class Reminder(models.Model):
    """Модель хранения настройки уведомлений"""

    habit = models.ForeignKey(
        Habit,
        on_delete=models.CASCADE,
        related_name="reminders"
    )

    send_time = models.TimeField()

    is_active = models.BooleanField(default=True)