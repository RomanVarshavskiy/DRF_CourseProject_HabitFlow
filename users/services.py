from users.models import User


def deactivate_inactive_users_service(cutoff_date):
    """Деактивирует пользователей, не заходивших в систему дольше заданного срока."""

    return User.objects.filter(
        is_active=True,
        last_login__lt=cutoff_date,
    ).update(is_active=False)
