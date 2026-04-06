from django.contrib import admin

from habits.models import Habit, Reminder  # название модели


@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    """Админ-панель для управления привычками."""

    list_display = (
        "id",
        "name",
        "place",
        "owner",
    )
    list_filter = ("name",)
    search_fields = ("name",)


@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    """Админ-панель для управления напоминаниями."""

    list_display = (
        "id",
        "is_active",
        "send_time",
    )
    list_filter = ("id",)
    search_fields = ("id",)
