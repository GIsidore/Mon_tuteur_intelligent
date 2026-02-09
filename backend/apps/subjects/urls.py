from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SubjectViewSet, LessonViewSet, ExerciseViewSet

router = DefaultRouter()
router.register(r'subjects', SubjectViewSet, basename='subject')
router.register(r'lessons', LessonViewSet, basename='lesson')
router.register(r'exercises', ExerciseViewSet, basename='exercise')

urlpatterns = [
    path('', include(router.urls)),
]
