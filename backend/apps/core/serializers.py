"""
Serializers de l'application core pour l'API REST.
"""

from rest_framework import serializers

from .models import (
    UserProfile,
    Subject,
    Lesson,
    Exercise,
    UserProgress,
    ExerciseAttempt,
    LearningPath,
    OfflineContent,
    PendingSync,
)


# ---------------------------------------------------------------------------
# UserProfile
# ---------------------------------------------------------------------------

class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer pour le profil utilisateur (lecture / mise à jour).

    Expose les champs publics et statistiques ; password en write_only.
    """

    password = serializers.CharField(write_only=True, required=False, min_length=8)

    class Meta:
        model = UserProfile
        fields = [
            "id",
            "username",
            "email",
            "level",
            "age",
            "avatar",
            "preferred_learning_style",
            "total_points",
            "streak_days",
            "created_at",
            "password",
        ]
        read_only_fields = ["total_points", "streak_days", "created_at"]

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        if password:
            instance.set_password(password)
        return super().update(instance, validated_data)


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer pour l'inscription d'un nouvel utilisateur.

    Vérifie que password et password_confirm correspondent ;
    crée l'utilisateur via create_user().
    """

    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = UserProfile
        fields = [
            "username",
            "email",
            "password",
            "password_confirm",
            "level",
            "age",
        ]

    def validate(self, attrs):
        if attrs.get("password") != attrs.get("password_confirm"):
            raise serializers.ValidationError(
                {"password_confirm": "Les deux mots de passe ne correspondent pas."}
            )
        attrs.pop("password_confirm")
        return attrs

    def create(self, validated_data):
        return UserProfile.objects.create_user(**validated_data)


# ---------------------------------------------------------------------------
# Subject
# ---------------------------------------------------------------------------

class SubjectSerializer(serializers.ModelSerializer):
    """
    Serializer pour une matière.

    lessons_count : nombre de leçons publiées pour le niveau de l'utilisateur
    (via request.user.level).
    """

    lessons_count = serializers.SerializerMethodField()

    class Meta:
        model = Subject
        fields = [
            "id",
            "name",
            "description",
            "icon",
            "color",
            "order",
            "lessons_count",
        ]

    def get_lessons_count(self, obj):
        request = self.context.get("request")
        if not request or not request.user or not request.user.is_authenticated:
            return 0
        user_level = getattr(request.user, "level", None)
        if not user_level:
            return 0
        return Lesson.objects.filter(
            subject=obj,
            is_published=True,
            level=user_level,
        ).count()


# ---------------------------------------------------------------------------
# Exercise
# ---------------------------------------------------------------------------

class ExerciseListSerializer(serializers.ModelSerializer):
    """
    Serializer pour lister les exercices (sans correct_answer).
    """

    class Meta:
        model = Exercise
        fields = [
            "id",
            "type",
            "question",
            "options",
            "points",
            "order",
            "hint",
            "difficulty",
        ]


class ExerciseDetailSerializer(serializers.ModelSerializer):
    """
    Serializer pour le détail d'un exercice (avec correct_answer et explanation).
    """

    class Meta:
        model = Exercise
        fields = [
            "id",
            "lesson",
            "type",
            "question",
            "options",
            "correct_answer",
            "explanation",
            "points",
            "difficulty",
            "hint",
            "image_url",
        ]


# ---------------------------------------------------------------------------
# Lesson
# ---------------------------------------------------------------------------

class LessonListSerializer(serializers.ModelSerializer):
    """
    Serializer pour lister les leçons avec infos sujet, nombre d'exercices
    et progression utilisateur.
    """

    subject_name = serializers.CharField(source="subject.name", read_only=True)
    subject_icon = serializers.CharField(source="subject.icon", read_only=True)
    exercises_count = serializers.SerializerMethodField()
    user_progress = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = [
            "id",
            "subject_name",
            "subject_icon",
            "level",
            "title",
            "description",
            "difficulty",
            "order",
            "estimated_duration",
            "exercises_count",
            "user_progress",
        ]

    def get_exercises_count(self, obj):
        return obj.exercises.count()

    def get_user_progress(self, obj):
        request = self.context.get("request")
        if not request or not request.user or not request.user.is_authenticated:
            return None
        try:
            progress = UserProgress.objects.get(user=request.user, lesson=obj)
            return {
                "status": progress.status,
                "score": progress.score,
                "is_completed": progress.status in ("completed", "mastered"),
            }
        except UserProgress.DoesNotExist:
            return None


class LessonDetailSerializer(serializers.ModelSerializer):
    """
    Serializer pour le détail d'une leçon avec sujet imbriqué,
    exercices, prérequis et progression utilisateur.
    """

    subject = SubjectSerializer(read_only=True)
    exercises = ExerciseListSerializer(many=True, read_only=True)
    prerequisites = serializers.SerializerMethodField()
    user_progress = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = [
            "id",
            "subject",
            "level",
            "title",
            "description",
            "content",
            "video_url",
            "difficulty",
            "estimated_duration",
            "order",
            "exercises",
            "prerequisites",
            "user_progress",
        ]

    def get_prerequisites(self, obj):
        return [
            {"id": p.id, "title": p.title}
            for p in obj.prerequisites.all().order_by("order", "title")
        ]

    def get_user_progress(self, obj):
        request = self.context.get("request")
        if not request or not request.user or not request.user.is_authenticated:
            return None
        try:
            progress = UserProgress.objects.get(user=request.user, lesson=obj)
            return {
                "status": progress.status,
                "score": progress.score,
                "attempts": progress.attempts,
                "time_spent": progress.time_spent,
                "completed_at": progress.completed_at,
                "is_completed": progress.status in ("completed", "mastered"),
            }
        except UserProgress.DoesNotExist:
            return None


# ---------------------------------------------------------------------------
# ExerciseAttempt & ExerciseSubmit
# ---------------------------------------------------------------------------

class ExerciseAttemptSerializer(serializers.ModelSerializer):
    """
    Serializer pour une tentative d'exercice (lecture).
    """

    class Meta:
        model = ExerciseAttempt
        fields = [
            "id",
            "exercise",
            "user_answer",
            "is_correct",
            "score",
            "error_category",
            "time_taken",
            "hint_used",
            "created_at",
        ]
        read_only_fields = ["is_correct", "score", "error_category"]


class ExerciseSubmitSerializer(serializers.Serializer):
    """
    Serializer pour la soumission d'une réponse à un exercice.

    answer : JSON (réponse de l'élève).
    time_taken : durée en secondes (min 0).
    hint_used : indique si un indice a été utilisé.
    """

    answer = serializers.JSONField()
    time_taken = serializers.IntegerField(min_value=0)
    hint_used = serializers.BooleanField(default=False)


# ---------------------------------------------------------------------------
# UserProgress
# ---------------------------------------------------------------------------

class UserProgressSerializer(serializers.ModelSerializer):
    """
    Serializer pour la progression utilisateur sur les leçons.
    """

    lesson_id = serializers.IntegerField(source="lesson.id", read_only=True)
    lesson_title = serializers.CharField(source="lesson.title", read_only=True)
    subject_name = serializers.CharField(
        source="lesson.subject.name",
        read_only=True,
    )

    class Meta:
        model = UserProgress
        fields = [
            "id",
            "lesson_id",
            "lesson_title",
            "subject_name",
            "status",
            "score",
            "attempts",
            "time_spent",
            "completed_at",
            "last_accessed",
        ]


# ---------------------------------------------------------------------------
# LearningPath
# ---------------------------------------------------------------------------

class LearningPathSerializer(serializers.ModelSerializer):
    """
    Serializer pour le parcours d'apprentissage adaptatif.
    """

    subject_name = serializers.CharField(source="subject.name", read_only=True)

    class Meta:
        model = LearningPath
        fields = [
            "id",
            "subject_name",
            "recommended_lessons",
            "weak_areas",
            "strong_areas",
            "last_updated",
        ]


# ---------------------------------------------------------------------------
# OfflineContent
# ---------------------------------------------------------------------------

class OfflineContentSerializer(serializers.ModelSerializer):
    """
    Serializer pour le contenu téléchargé (hors ligne).
    """

    lesson_title = serializers.CharField(source="lesson.title", read_only=True)

    class Meta:
        model = OfflineContent
        fields = [
            "id",
            "lesson",
            "lesson_title",
            "downloaded_at",
            "last_synced",
            "is_active",
        ]


# ---------------------------------------------------------------------------
# PendingSync
# ---------------------------------------------------------------------------

class PendingSyncSerializer(serializers.ModelSerializer):
    """
    Serializer pour les données en attente de synchronisation.
    """

    class Meta:
        model = PendingSync
        fields = [
            "id",
            "data_type",
            "data_payload",
            "created_at",
            "synced",
            "synced_at",
        ]
        read_only_fields = ["created_at", "synced", "synced_at"]
