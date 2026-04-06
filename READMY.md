# HabitFlow — Habit Tracker API

Backend часть SPA веб-приложения для отслеживания полезных привычек по методике из книги  
«Атомные привычки» (James Clear — Atomic Habits).

Проект реализован на Django REST Framework с использованием Celery, Redis и Telegram для отправки напоминаний.

---

# Описание проекта

Сервис позволяет пользователям:
- создавать полезные привычки
- привязывать приятные привычки как вознаграждение
- получать напоминания о привычках
- отмечать выполнение привычек
- просматривать публичные привычки других пользователей
- получать уведомления в Telegram

Проект реализован как backend для SPA приложения.

---

# Технологии

- Python 3
- Django
- Django REST Framework
- PostgreSQL
- Celery
- Redis
- Telegram Bot API
- Docker (опционально)
- Coverage
- Flake8
- drf-spectacular (Swagger / Redoc)
- django-filter
- CORS headers

---

# Архитектура проекта
habitflow/
│
├── config/ # настройки проекта
├── habits/ # приложение привычек
│ ├── models.py
│ ├── serializers.py
│ ├── views.py
│ ├── validators.py
│ ├── permissions.py
│ ├── tasks.py
│ ├── services.py
│ ├── tests/
│
├── users/ # приложение пользователей
│ ├── models.py
│ ├── serializers.py
│ ├── views.py
│ ├── services.py
│ ├── tasks.py
│
├── manage.py
├── requirements.txt
├── README.md
└── .env


---

# Модели

## User
Кастомная модель пользователя с авторизацией по email.

Поля:
- email
- phone
- avatar
- tg_nick
- telegram_chat_id

---

## Habit
### Модель привычки.

#### Поля:
- owner — пользователь
- place — место выполнения
- time — время выполнения
- action — действие
- is_pleasant — приятная привычка
- related_habit — связанная привычка
- periodicity — периодичность
- reward — вознаграждение
- execution_time — время выполнения
- is_public — публичная привычка
- created_at — дата создания

---

## Reminder
### Напоминание о привычке.

#### Поля:
- habit
- send_time
- is_active

---

## HabitLog
### Лог выполнения привычки.

#### Поля:
- user
- habit
- completed_at

---

# Бизнес-логика и валидаторы

Реализованы следующие проверки:

1. Нельзя одновременно указывать:
   - связанную привычку
   - вознаграждение

2. Время выполнения привычки ≤ 120 секунд

3. В связанные привычки можно добавлять только приятные привычки

4. У приятной привычки:
   - не может быть вознаграждения
   - не может быть связанной привычки

5. Привычка должна выполняться не реже 1 раза в 7 дней

---

## Права доступа

| Действие | Доступ |
|----------|--------|
| Просмотр своих привычек | Автор |
| Создание привычек | Автор |
| Редактирование | Только владелец |
| Удаление | Только владелец |
| Просмотр публичных привычек | Все пользователи |
| Логи привычек | Только владелец |

---

## API эндпоинты

### Авторизация и пользователи

| Метод | URL | Описание |
|------|-----|----------|
| POST | /users/register/ | Регистрация |
| POST | /users/login/ | Авторизация |
| GET | /users/ | Список пользователей |

---

### Привычки

| Метод | URL | Описание |
|------|-----|----------|
| GET | /habits/ | Список привычек пользователя |
| POST | /habits/ | Создание привычки |
| GET | /habits/{id}/ | Детали |
| PATCH | /habits/{id}/ | Редактирование |
| DELETE | /habits/{id}/ | Удаление |
| POST | /habits/{id}/complete/ | Отметить выполнение |

---

### Публичные привычки

| Метод | URL |
|------|-----|
| GET | /habits/public/ |

---

### Логи привычек

| Метод | URL |
|------|-----|
| GET | /habitlogs/ |
| POST | /habitlogs/ |

---

### Пагинация

Для списка привычек реализована пагинация:
- 5 привычек на страницу

Пример ответа:
```json
{
  "count": 20,
  "next": "http://localhost:8000/habits/?page=2",
  "previous": null,
  "results": [...]
}
```

## Telegram уведомления

Сервис отправляет напоминания о привычках через Telegram.

Условия отправки:

- Напоминание активно
- У пользователя есть telegram_chat_id
- Привычка не выполнялась недавно
- Наступило время напоминания

Отправка реализована через Celery.

## Celery и Redis

Используется для:

- отправки напоминаний
- фоновых задач

Запуск:
```
celery -A config worker -l info
celery -A config beat -l info
```
Redis должен быть запущен:
```
redis-server
```
## Установка проекта
### 1. Клонирование репозитория
```
git clone https://github.com/USERNAME/habitflow.git
cd habitflow
```
### 2. Создание виртуального окружения
```
python -m venv venv
source venv/bin/activate
```
### 3. Установка зависимостей
```
pip install -r requirements.txt
```
### 4. Создать .env файл
SECRET_KEY=your_secret_key
DEBUG=True

POSTGRES_DB=habitflow
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

REDIS_HOST=localhost
REDIS_PORT=6379

TELEGRAM_BOT_TOKEN=your_token
### 5. Применить миграции
```
python manage.py migrate
```
### 6. Создать суперпользователя
```
python manage.py createsuperuser
```
### 7. Запуск сервера
```
python manage.py runserver
```
## Тестирование

### Запуск тестов:
```
python manage.py test
```
### Покрытие тестами:
```
coverage run manage.py test
coverage report
coverage html
```
### HTML отчет:
```
htmlcov/index.html
```

## Документация API

### Swagger:
/swagger/

### Redoc:
/redoc/

## Проверка качества кода
```
flake8
```
Проект должен проходить проверку Flake8 без ошибок (кроме миграций).

## Покрытие тестами

### Требование проекта:
```
Coverage >= 80%
```
### Проверка:
```
coverage report
```
## Автор
Учебный проект Django REST Framework.
