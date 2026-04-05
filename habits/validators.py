from rest_framework.serializers import ValidationError


def validate_reward_and_related(reward, related_habit):
    if reward and related_habit:
        raise ValidationError(
            "Нельзя одновременно указывать вознаграждение и связанную привычку."
        )


def validate_related_habit(related_habit):
    if related_habit and not related_habit.is_pleasant:
        raise ValidationError(
            "Связанная привычка должна быть приятной."
        )


def validate_pleasant_habit(is_pleasant, reward, related_habit):
    if is_pleasant:
        if reward:
            raise ValidationError(
                "У приятной привычки не может быть вознаграждения."
            )
        if related_habit:
            raise ValidationError(
                "У приятной привычки не может быть связанной привычки."
            )


def validate_execution_time(execution_time):
    if execution_time and execution_time > 120:
        raise ValidationError(
            "Время выполнения не должно превышать 120 секунд."
        )


def validate_periodicity(periodicity):
    if periodicity > 7:
        raise ValidationError(
            "Периодичность не может быть больше 7 дней."
        )

    