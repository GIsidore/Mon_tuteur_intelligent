from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

router = DefaultRouter()
router.register("subjects", views.SubjectViewSet, basename="subject")
router.register("lessons", views.LessonViewSet, basename="lesson")
router.register("exercises", views.ExerciseViewSet, basename="exercise")
router.register("progress", views.ProgressViewSet, basename="progress")

urlpatterns = [
    # Authentication
    path("auth/register/", views.register, name="register"),
    path("auth/login/", views.login, name="login"),
    path("auth/logout/", views.logout, name="logout"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    # Adaptive Learning
    path("adaptive/adjust-difficulty/", views.adjust_difficulty_view, name="adjust_difficulty"),
    path("adaptive/learning-path/", views.get_learning_path, name="learning_path"),
    path("adaptive/recommendations/", views.get_recommendations, name="recommendations"),
    # Offline Mode
    path("offline/download/", views.download_offline_content, name="download_offline"),
    path("offline/content/", views.get_offline_content, name="get_offline_content"),
    path("offline/sync/", views.sync_offline_data, name="sync_offline"),
    # Router URLs
    path("", include(router.urls)),
]
