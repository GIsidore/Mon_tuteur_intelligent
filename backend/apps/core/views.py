"""
Vues API : authentification (register, login, logout) et ViewSets (Subject, Lesson, Exercise, Progress).
"""

from datetime import timedelta
from django.utils import timezone
from django.db.models import Avg, Sum, Count
from django.shortcuts import get_object_or_404
from rest_framework import viewsets, filters, status
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django_filters.rest_framework import DjangoFilterBackend

from .models import (
    Subject,
    Lesson,
    Exercise,
    ExerciseAttempt,
    UserProgress,
    OfflineContent,
    PendingSync,
)
from .serializers import (
    UserProfileSerializer,
    UserRegistrationSerializer,
    SubjectSerializer,
    LessonListSerializer,
    LessonDetailSerializer,
    ExerciseListSerializer,
    ExerciseDetailSerializer,
    ExerciseSubmitSerializer,
    UserProgressSerializer,
)
from .utils import correct_exercise, analyze_errors, adapt_difficulty, generate_learning_path


# ---------------------------------------------------------------------------
# Auth (api_view)
# ---------------------------------------------------------------------------

@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    """
    Inscription d'un nouvel utilisateur et génération des tokens JWT.

    Request:
        POST /api/auth/register/
        Body: { "username", "email", "password", "password_confirm", "level?", "age?" }

    Response (201):
        { "user": { ... }, "tokens": { "refresh": "...", "access": "..." } }

    Response (400):
        { "field": ["error"] }
    """
    serializer = UserRegistrationSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    user = serializer.save()
    refresh = RefreshToken.for_user(user)
    return Response(
        {
            "user": UserProfileSerializer(user).data,
            "tokens": {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
            },
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    """
    Connexion : authentification puis tokens JWT ; met à jour le streak.

    Request:
        POST /api/auth/login/
        Body: { "username", "password" }

    Response (200):
        { "user": { ... }, "tokens": { "refresh": "...", "access": "..." } }

    Response (401):
        { "detail": "Identifiants invalides." }
    """
    username = request.data.get("username")
    password = request.data.get("password")
    user = authenticate(request, username=username, password=password)
    if user is None:
        return Response(
            {"detail": "Identifiants invalides."},
            status=status.HTTP_401_UNAUTHORIZED,
        )
    user.update_streak()
    refresh = RefreshToken.for_user(user)
    return Response(
        {
            "user": UserProfileSerializer(user).data,
            "tokens": {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
            },
        },
        status=status.HTTP_200_OK,
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout(request):
    """
    Déconnexion : blacklist du refresh token fourni.

    Request:
        POST /api/auth/logout/
        Body: { "refresh": "<refresh_token>" }

    Response (200):
        { "message": "Déconnexion réussie" }
    """
    refresh_token = request.data.get("refresh")
    if not refresh_token:
        return Response(
            {"detail": "Le token refresh est requis."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    try:
        token = RefreshToken(refresh_token)
        token.blacklist()
    except Exception:
        pass
    return Response(
        {"message": "Déconnexion réussie"},
        status=status.HTTP_200_OK,
    )


# ---------------------------------------------------------------------------
# ViewSets
# ---------------------------------------------------------------------------

class SubjectViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet en lecture seule pour les matières.

    Filtre optionnel par niveau via paramètre de requête : ?level=CP1
    """

    serializer_class = SubjectSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Subject.objects.filter(is_active=True)
        level = self.request.query_params.get("level")
        if level:
            qs = qs.filter(lessons__level=level).distinct()
        return qs.order_by("order", "name")


class LessonViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet en lecture seule pour les leçons.

    Filtre par niveau de l'utilisateur, is_published=True.
    Liste : LessonListSerializer ; détail : LessonDetailSerializer.
    Action : GET .../similar/ pour 5 leçons similaires.
    """

    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["subject", "difficulty", "level"]
    search_fields = ["title", "description"]
    ordering_fields = ["order", "created_at", "difficulty"]

    def get_queryset(self):
        user = self.request.user
        level = getattr(user, "level", None)
        qs = Lesson.objects.filter(is_published=True)
        if level:
            qs = qs.filter(level=level)
        return qs.select_related("subject").prefetch_related(
            "exercises",
            "prerequisites",
        ).order_by("subject", "level", "order")

    def get_serializer_class(self):
        if self.action == "retrieve":
            return LessonDetailSerializer
        return LessonListSerializer

    @action(detail=True, methods=["get"], url_path="similar")
    def similar(self, request, pk=None):
        """
        Retourne 5 leçons similaires (même subject, level, difficulty), excluant la leçon courante.
        """
        lesson = self.get_object()
        similar_qs = (
            Lesson.objects.filter(
                is_published=True,
                subject=lesson.subject,
                level=lesson.level,
                difficulty=lesson.difficulty,
            )
            .exclude(pk=lesson.pk)
            .select_related("subject")[:5]
        )
        serializer = LessonListSerializer(
            similar_qs,
            many=True,
            context={"request": request},
        )
        return Response(serializer.data)


class ExerciseViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet en lecture seule pour les exercices.
    Action POST submit : soumission d'une réponse et correction.
    """

    queryset = Exercise.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["lesson", "type", "difficulty"]

    def get_serializer_class(self):
        if self.action == "retrieve":
            return ExerciseDetailSerializer
        return ExerciseListSerializer

    @action(detail=True, methods=["post"], url_path="submit")
    def submit(self, request, pk=None):
        """
        POST /api/exercises/{id}/submit/
        Body: { answer, time_taken, hint_used }
        """
        exercise = self.get_object()
        serializer = ExerciseSubmitSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        data = serializer.validated_data
        user_answer = data["answer"]
        time_taken = data["time_taken"]
        hint_used = data["hint_used"]

        result = correct_exercise(exercise, user_answer)
        error_category = analyze_errors(
            request.user, exercise, result["is_correct"], user_answer
        ) if not result["is_correct"] else None

        ExerciseAttempt.objects.create(
            user=request.user,
            exercise=exercise,
            user_answer=user_answer,
            is_correct=result["is_correct"],
            score=result["score"],
            error_category=error_category,
            time_taken=time_taken,
            hint_used=hint_used,
        )

        lesson = exercise.lesson
        progress, _ = UserProgress.objects.get_or_create(
            user=request.user,
            lesson=lesson,
            defaults={"status": "in_progress", "attempts": 0, "time_spent": 0},
        )
        progress.attempts += 1
        progress.time_spent += time_taken

        agg = ExerciseAttempt.objects.filter(
            user=request.user,
            exercise__lesson=lesson,
        ).aggregate(avg_score=Avg("score"))
        avg_score = agg["avg_score"] or 0.0
        progress.score = round(avg_score, 2)

        lesson_exercise_ids = set(
            Exercise.objects.filter(lesson=lesson).values_list("id", flat=True)
        )
        attempted_ids = set(
            ExerciseAttempt.objects.filter(
                user=request.user,
                exercise__lesson=lesson,
            ).values_list("exercise_id", flat=True).distinct()
        )
        all_attempted = lesson_exercise_ids and lesson_exercise_ids <= attempted_ids
        if all_attempted:
            progress.status = "mastered" if avg_score >= 80 else "completed"
            if progress.completed_at is None:
                progress.completed_at = timezone.now()
        progress.save()

        if result["is_correct"]:
            request.user.total_points += exercise.points
            request.user.save(update_fields=["total_points"])

        points_earned = exercise.points if result["is_correct"] else 0
        next_ex = (
            Exercise.objects.filter(lesson=lesson, order__gt=exercise.order)
            .order_by("order")
            .first()
        )
        next_exercise = (
            {"id": next_ex.id, "question": next_ex.question[:100]}
            if next_ex else None
        )

        payload = {
            "is_correct": result["is_correct"],
            "score": result["score"],
            "explanation": result["explanation"],
            "error_category": error_category,
            "points_earned": points_earned,
            "retry_allowed": True,
            "next_exercise": next_exercise,
        }
        if not result["is_correct"] and "correct_answer" in result:
            payload["correct_answer"] = result["correct_answer"]
        return Response(payload)


class ProgressViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet pour la progression utilisateur.
    list() retourne un dashboard complet ; actions stats et by-subject.
    """

    serializer_class = UserProgressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            UserProgress.objects.filter(user=self.request.user)
            .select_related("lesson", "lesson__subject")
            .order_by("-last_accessed")
        )

    def list(self, request, *args, **kwargs):
        """Dashboard complet : user, overall_stats, by_subject, recent_activity."""
        user = request.user
        progress_list = list(self.get_queryset())
        lessons_completed = sum(1 for p in progress_list if p.status in ("completed", "mastered"))
        user_level = getattr(user, "level", None)
        if user_level:
            total_lessons = Lesson.objects.filter(
                is_published=True, level=user_level
            ).count()
        else:
            total_lessons = Lesson.objects.filter(is_published=True).count()
        progress_percentage = (
            round(100.0 * lessons_completed / total_lessons, 2) if total_lessons else 0.0
        )
        scores = [p.score for p in progress_list if p.score is not None]
        average_score = round(sum(scores) / len(scores), 2) if scores else 0.0
        total_time_spent = sum(p.time_spent for p in progress_list)
        exercises_completed = ExerciseAttempt.objects.filter(
            user=user,
            is_correct=True,
        ).values("exercise").distinct().count()

        by_subject_raw = {}
        for p in progress_list:
            sub = p.lesson.subject
            if sub.id not in by_subject_raw:
                by_subject_raw[sub.id] = {
                    "subject": sub.name,
                    "subject_id": sub.id,
                    "icon": sub.icon,
                    "color": sub.color,
                    "progress_list": [],
                }
            by_subject_raw[sub.id]["progress_list"].append(p)
        by_subject = []
        for sid, data in by_subject_raw.items():
            pl = data["progress_list"]
            completed = sum(1 for p in pl if p.status in ("completed", "mastered"))
            if user_level:
                total = Lesson.objects.filter(
                    subject_id=sid, is_published=True, level=user_level
                ).count()
            else:
                total = Lesson.objects.filter(
                    subject_id=sid, is_published=True
                ).count()
            pct = round(100.0 * completed / total, 2) if total else 0.0
            scores_sub = [p.score for p in pl if p.score is not None]
            avg_sub = round(sum(scores_sub) / len(scores_sub), 2) if scores_sub else 0.0
            by_subject.append({
                "subject": data["subject"],
                "subject_id": data["subject_id"],
                "icon": data["icon"],
                "color": data["color"],
                "progress_percentage": pct,
                "average_score": avg_sub,
                "lessons_completed": completed,
                "total_lessons": total,
            })

        recent = sorted(
            [p for p in progress_list if p.completed_at],
            key=lambda p: p.completed_at,
            reverse=True,
        )[:5]
        recent_activity = [
            {
                "lesson_id": p.lesson_id,
                "lesson_title": p.lesson.title,
                "subject": p.lesson.subject.name,
                "score": p.score,
                "completed_at": p.completed_at,
            }
            for p in recent
        ]

        return Response({
            "user": {
                "username": user.username,
                "level": user.level,
                "streak_days": user.streak_days,
                "total_points": user.total_points,
            },
            "overall_stats": {
                "lessons_completed": lessons_completed,
                "total_lessons": total_lessons,
                "progress_percentage": progress_percentage,
                "average_score": average_score,
                "total_time_spent": total_time_spent,
                "exercises_completed": exercises_completed,
            },
            "by_subject": by_subject,
            "recent_activity": recent_activity,
        })

    @action(detail=False, methods=["get"], url_path="stats")
    def stats(self, request):
        """
        GET /api/progress/stats/
        performance_by_type, error_analysis, total_attempts, success_rate.
        """
        attempts = ExerciseAttempt.objects.filter(user=request.user)
        total_attempts = attempts.count()
        correct_count = attempts.filter(is_correct=True).count()
        success_rate = round(100.0 * correct_count / total_attempts, 2) if total_attempts else 0.0

        by_type = {}
        for ex_type in ["QCM", "TEXT", "MATCH", "ORDER", "TRUEFALSE"]:
            qs = attempts.filter(exercise__type=ex_type)
            total = qs.count()
            correct = qs.filter(is_correct=True).count()
            acc = round(100.0 * correct / total, 2) if total else 0.0
            by_type[ex_type] = {
                "label": ex_type,
                "total": total,
                "correct": correct,
                "accuracy": acc,
            }
        performance_by_type = by_type

        error_qs = attempts.filter(is_correct=False).exclude(error_category="")
        error_counts = {}
        for cat in ["calculation", "comprehension", "carelessness", "method"]:
            error_counts[cat] = {
                "label": cat,
                "count": error_qs.filter(error_category=cat).count(),
            }
        error_analysis = error_counts

        return Response({
            "performance_by_type": performance_by_type,
            "error_analysis": error_analysis,
            "total_attempts": total_attempts,
            "success_rate": success_rate,
        })

    @action(
        detail=False,
        methods=["get"],
        url_path=r"by-subject/(?P<subject_id>[^/.]+)",
    )
    def by_subject(self, request, subject_id=None):
        """
        GET /api/progress/by-subject/{subject_id}/
        Progression détaillée pour une matière.
        """
        subject = get_object_or_404(Subject, pk=subject_id)
        progress_list = (
            UserProgress.objects.filter(user=request.user, lesson__subject=subject)
            .select_related("lesson", "lesson__subject")
            .order_by("lesson__order")
        )
        serializer = UserProgressSerializer(
            progress_list,
            many=True,
            context={"request": request},
        )
        return Response({
            "subject": subject.name,
            "subject_id": subject.id,
            "progress": serializer.data,
        })


# ---------------------------------------------------------------------------
# Vues adaptatives
# ---------------------------------------------------------------------------

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def adjust_difficulty_view(request):
    """
    POST /api/adaptive/adjust-difficulty/
    Body: { lesson_id: int, current_score: float }
    Retourne: difficulty_adjusted, new_difficulty, reason, recommended_actions, next_exercises.
    """
    lesson_id = request.data.get("lesson_id")
    current_score = request.data.get("current_score", 0.0)
    if lesson_id is None:
        return Response(
            {"detail": "lesson_id requis."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    lesson = get_object_or_404(Lesson, pk=lesson_id)
    result = adapt_difficulty(request.user, lesson, current_score)
    return Response(result)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_learning_path(request):
    """
    GET /api/adaptive/learning-path/?subject={id}
    Retourne: subject, current_level, next_lessons (lesson_id, title, difficulty, priority, reason, type).
    """
    subject_id = request.query_params.get("subject")
    if not subject_id:
        return Response(
            {"detail": "Paramètre subject requis."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    subject = get_object_or_404(Subject, pk=subject_id)
    next_lessons = generate_learning_path(request.user, subject)
    return Response({
        "subject": subject.name,
        "subject_id": subject.id,
        "current_level": getattr(request.user, "level", None),
        "next_lessons": next_lessons,
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_recommendations(request):
    """
    GET /api/adaptive/recommendations/
    Retourne: daily_goal, today_progress, recommended_today, review_due.
    review_due : leçons non accédées depuis 7 jours ou progression < 50%.
    """
    user = request.user
    user_level = getattr(user, "level", None)
    today = timezone.now().date()
    seven_days_ago = today - timedelta(days=7)

    daily_goal = {"lessons": 2, "exercises": 20, "minutes": 30}

    today_attempts = ExerciseAttempt.objects.filter(
        user=user,
        created_at__date=today,
    )
    today_exercises = today_attempts.values("exercise").distinct().count()
    today_lessons = today_attempts.values("exercise__lesson").distinct().count()
    today_progress = {"lessons": today_lessons, "exercises": today_exercises}

    lessons_qs = Lesson.objects.filter(is_published=True)
    if user_level:
        lessons_qs = lessons_qs.filter(level=user_level)
    lessons_qs = lessons_qs.select_related("subject").order_by("subject", "order")

    recommended_today = []
    seen_lesson_ids = set()
    for lesson in lessons_qs[:10]:
        if lesson.id in seen_lesson_ids:
            continue
        progress = UserProgress.objects.filter(
            user=user,
            lesson=lesson,
        ).first()
        if progress and progress.status in ("completed", "mastered"):
            continue
        seen_lesson_ids.add(lesson.id)
        recommended_today.append({
            "lesson_id": lesson.id,
            "title": lesson.title,
            "reason": "Suite du programme" if progress else "Nouvelle leçon",
            "estimated_time": lesson.estimated_duration,
        })
        if len(recommended_today) >= 5:
            break

    review_due = []
    for progress in UserProgress.objects.filter(user=user).select_related(
        "lesson", "lesson__subject"
    ).order_by("-last_accessed"):
        if progress.last_accessed:
            last_date = progress.last_accessed.date() if hasattr(
                progress.last_accessed, "date"
            ) else progress.last_accessed
        else:
            last_date = None
        score = progress.score or 0
        if (last_date and last_date < seven_days_ago) or score < 50:
            review_due.append({
                "lesson_id": progress.lesson_id,
                "lesson_title": progress.lesson.title,
                "last_accessed": progress.last_accessed,
                "score": progress.score,
            })
        if len(review_due) >= 5:
            break

    return Response({
        "daily_goal": daily_goal,
        "today_progress": today_progress,
        "recommended_today": recommended_today,
        "review_due": review_due,
    })


# ---------------------------------------------------------------------------
# Vues offline
# ---------------------------------------------------------------------------

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def download_offline_content(request):
    """
    POST /api/offline/download/
    Body: { lesson_ids: [1, 2, 3] }
    Crée OfflineContent pour chaque leçon, retourne le package téléchargeable.
    """
    lesson_ids = request.data.get("lesson_ids") or []
    if not lesson_ids:
        return Response(
            {"detail": "lesson_ids requis (liste d'IDs)."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    user = request.user
    lessons_data = []
    total_bytes = 0
    for lid in lesson_ids:
        lesson = (
            Lesson.objects.filter(pk=lid, is_published=True)
            .prefetch_related("exercises")
            .first()
        )
        if not lesson:
            continue
        offline, _ = OfflineContent.objects.get_or_create(
            user=user,
            lesson=lesson,
            defaults={"is_active": True},
        )
        exercises_data = [
            {
                "id": e.id,
                "question": e.question,
                "type": e.type,
                "options": e.options,
                "points": e.points,
            }
            for e in lesson.exercises.all()
        ]
        package_lesson = {
            "id": lesson.id,
            "title": lesson.title,
            "content": lesson.content,
            "exercises": exercises_data,
        }
        lessons_data.append(package_lesson)
        total_bytes += len(lesson.content or "") + sum(
            len(e.question or "") for e in lesson.exercises.all()
        )
    size_mb = round(total_bytes / (1024 * 1024), 4)
    download_id = timezone.now().strftime("%Y%m%d%H%M%S") + f"-{user.id}"
    return Response({
        "download_package": {
            "lessons": lessons_data,
            "size_mb": size_mb,
        },
        "download_id": download_id,
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_offline_content(request):
    """
    GET /api/offline/content/
    Retourne la liste des contenus hors ligne de l'utilisateur avec détails des leçons.
    """
    qs = (
        OfflineContent.objects.filter(user=request.user, is_active=True)
        .select_related("lesson", "lesson__subject")
        .order_by("-downloaded_at")
    )
    data = [
        {
            "id": oc.id,
            "lesson_id": oc.lesson_id,
            "lesson_title": oc.lesson.title,
            "subject_name": oc.lesson.subject.name,
            "downloaded_at": oc.downloaded_at,
            "last_synced": oc.last_synced,
            "is_active": oc.is_active,
        }
        for oc in qs
    ]
    return Response(data)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def sync_offline_data(request):
    """
    POST /api/offline/sync/
    Body: { sync_data: [{ type: 'exercise_attempt'|'progress_update', timestamp, payload }, ...] }
    Crée ExerciseAttempt ou met à jour UserProgress ; gère les doublons (timestamp).
    Retourne: synced_count, failed_count, conflicts: [], updated_progress: {...}
    """
    sync_data = request.data.get("sync_data") or []
    user = request.user
    synced_count = 0
    failed_count = 0
    conflicts = []
    processed_timestamps = set()
    updated_progress_ids = set()
    updated_progress_summary = {}

    for item in sync_data:
        item_type = item.get("type")
        timestamp = item.get("timestamp")
        payload = item.get("payload") or {}
        key = (timestamp, item_type)
        if timestamp is not None and key in processed_timestamps:
            conflicts.append({"timestamp": timestamp, "type": item_type, "reason": "doublon"})
            failed_count += 1
            continue
        if timestamp is not None:
            processed_timestamps.add(key)

        try:
            if item_type == "exercise_attempt":
                exercise_id = payload.get("exercise_id")
                if not exercise_id:
                    failed_count += 1
                    conflicts.append({"payload": payload, "reason": "exercise_id manquant"})
                    continue
                exercise = get_object_or_404(Exercise, pk=exercise_id)
                ExerciseAttempt.objects.create(
                    user=user,
                    exercise=exercise,
                    user_answer=payload.get("user_answer", {}),
                    is_correct=payload.get("is_correct", False),
                    score=payload.get("score", 0.0),
                    error_category=payload.get("error_category") or None,
                    time_taken=payload.get("time_taken", 0),
                    hint_used=payload.get("hint_used", False),
                )
                synced_count += 1
            elif item_type == "progress_update":
                lesson_id = payload.get("lesson_id")
                if not lesson_id:
                    failed_count += 1
                    conflicts.append({"payload": payload, "reason": "lesson_id manquant"})
                    continue
                lesson = get_object_or_404(Lesson, pk=lesson_id)
                progress, created = UserProgress.objects.update_or_create(
                    user=user,
                    lesson=lesson,
                    defaults={
                        "status": payload.get("status", "in_progress"),
                        "score": payload.get("score"),
                        "attempts": payload.get("attempts", 0),
                        "time_spent": payload.get("time_spent", 0),
                        "completed_at": payload.get("completed_at"),
                    },
                )
                updated_progress_ids.add(progress.id)
                updated_progress_summary[str(lesson_id)] = {
                    "status": progress.status,
                    "score": progress.score,
                    "attempts": progress.attempts,
                }
                synced_count += 1
            else:
                failed_count += 1
                conflicts.append({"type": item_type, "reason": "type inconnu"})
        except Exception as e:
            failed_count += 1
            conflicts.append({"payload": payload, "reason": str(e)})

    return Response({
        "synced_count": synced_count,
        "failed_count": failed_count,
        "conflicts": conflicts,
        "updated_progress": updated_progress_summary,
    })
