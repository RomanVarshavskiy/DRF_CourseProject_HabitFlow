from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .apps import HabitsConfig
from .views import HabitLogViewSet, HabitViewSet, PublicHabitListAPIView

app_name = HabitsConfig.name

router = DefaultRouter()
router.register(r"habits", HabitViewSet, basename="habits")
router.register(r"habit-logs", HabitLogViewSet, basename="habit-logs")

urlpatterns = [
    path("", include(router.urls)),
    path("public/", PublicHabitListAPIView.as_view(), name="public-habits"),
]
