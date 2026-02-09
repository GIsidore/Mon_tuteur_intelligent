from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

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


@admin.register(UserProfile)
class UserProfileAdmin(BaseUserAdmin):
    list_display = [
        "username",
        "email",
        "level",
        "total_points",
        "streak_days",
        "is_staff",
        "created_at",
    ]
    list_filter = ["level", "is_staff", "is_active", "created_at"]
    search_fields = ["username", "email", "first_name", "last_name"]
    ordering = ["-created_at"]

    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "Profil Élève",
            {
                "fields": (
                    "level",
                    "age",
                    "avatar",
                    "preferred_learning_style",
                    "total_points",
                    "streak_days",
                    "last_login_date",
                )
            },
        ),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (
            "Profil Élève",
            {
                "fields": ("level", "age", "preferred_learning_style"),
            },
        ),
    )


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ["name", "color", "order", "is_active", "created_at"]
    list_filter = ["is_active", "created_at"]
    search_fields = ["name", "description"]
    ordering = ["order", "name"]
    list_editable = ["order", "is_active"]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "subject",
        "level",
        "difficulty",
        "order",
        "is_published",
        "created_at",
    ]
    list_filter = ["subject", "level", "difficulty", "is_published", "created_at"]
    search_fields = ["title", "description", "content"]
    filter_horizontal = ["prerequisites"]
    ordering = ["subject", "level", "order"]
    list_editable = ["order", "is_published"]

    fieldsets = (
        (
            "Informations de base",
            {
                "fields": ("subject", "level", "title", "description"),
            },
        ),
        (
            "Contenu",
            {
                "fields": ("content", "video_url"),
            },
        ),
        (
            "Paramètres",
            {
                "fields": (
                    "difficulty",
                    "order",
                    "estimated_duration",
                    "prerequisites",
                    "is_published",
                ),
            },
        ),
    )


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = [
        "get_question_preview",
        "lesson",
        "type",
        "difficulty",
        "points",
        "order",
    ]
    list_filter = ["type", "difficulty", "lesson__subject", "lesson__level"]
    search_fields = ["question", "explanation"]
    ordering = ["lesson", "order"]
    list_editable = ["order"]

    def get_question_preview(self, obj):
        return obj.question[:50] + "..." if len(obj.question) > 50 else obj.question

    get_question_preview.short_description = "Question"

    fieldsets = (
        (
            "Question",
            {
                "fields": ("lesson", "question", "type", "image_url"),
            },
        ),
        (
            "Réponses",
            {
                "fields": ("options", "correct_answer", "explanation", "hint"),
            },
        ),
        (
            "Paramètres",
            {
                "fields": ("difficulty", "points", "order"),
            },
        ),
    )


@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    list_display = [
        "user",
        "lesson",
        "status",
        "score",
        "attempts",
        "time_spent_minutes",
        "completed_at",
    ]
    list_filter = ["status", "lesson__subject", "lesson__level", "completed_at"]
    search_fields = ["user__username", "lesson__title"]
    readonly_fields = ["last_accessed", "created_at"]
    date_hierarchy = "completed_at"

    def time_spent_minutes(self, obj):
        return f"{obj.time_spent // 60} min"

    time_spent_minutes.short_description = "Temps passé"

    def created_at(self, obj):
        return obj.last_accessed

    created_at.short_description = "Créé le"


@admin.register(ExerciseAttempt)
class ExerciseAttemptAdmin(admin.ModelAdmin):
    list_display = [
        "user",
        "get_exercise_preview",
        "is_correct",
        "score",
        "error_category",
        "hint_used",
        "created_at",
    ]
    list_filter = [
        "is_correct",
        "error_category",
        "hint_used",
        "created_at",
        "exercise__type",
    ]
    search_fields = ["user__username", "exercise__question"]
    readonly_fields = ["created_at"]
    date_hierarchy = "created_at"
    ordering = ["-created_at"]

    def get_exercise_preview(self, obj):
        return obj.exercise.question[:40] + "..."

    get_exercise_preview.short_description = "Exercice"


@admin.register(LearningPath)
class LearningPathAdmin(admin.ModelAdmin):
    list_display = [
        "user",
        "subject",
        "weak_areas_count",
        "strong_areas_count",
        "last_updated",
    ]
    list_filter = ["subject", "last_updated"]
    search_fields = ["user__username"]
    readonly_fields = ["last_updated"]

    def weak_areas_count(self, obj):
        return len(obj.weak_areas) if obj.weak_areas else 0

    weak_areas_count.short_description = "Zones faibles"

    def strong_areas_count(self, obj):
        return len(obj.strong_areas) if obj.strong_areas else 0

    strong_areas_count.short_description = "Points forts"


@admin.register(OfflineContent)
class OfflineContentAdmin(admin.ModelAdmin):
    list_display = [
        "user",
        "lesson",
        "downloaded_at",
        "last_synced",
        "is_active",
    ]
    list_filter = ["is_active", "downloaded_at", "last_synced"]
    search_fields = ["user__username", "lesson__title"]
    readonly_fields = ["downloaded_at"]
    date_hierarchy = "downloaded_at"


@admin.register(PendingSync)
class PendingSyncAdmin(admin.ModelAdmin):
    list_display = [
        "user",
        "data_type",
        "synced",
        "created_at",
        "synced_at",
    ]
    list_filter = ["synced", "data_type", "created_at"]
    search_fields = ["user__username"]
    readonly_fields = ["created_at", "synced_at"]
    date_hierarchy = "created_at"
    ordering = ["-created_at"]


admin.site.site_header = "Tuteur Intelligent - Administration"
admin.site.site_title = "Administration Tuteur"
admin.site.index_title = "Gestion de la plateforme éducative"
