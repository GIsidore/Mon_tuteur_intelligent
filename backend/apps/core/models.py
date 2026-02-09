"""
Modèles de l'application core pour l'application éducative.
"""

from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.contrib.auth.models import AbstractUser


# ---------------------------------------------------------------------------
# UserProfile
# ---------------------------------------------------------------------------

class UserProfile(AbstractUser):
    """
    Profil utilisateur étendant AbstractUser.

    Stocke le niveau scolaire, le style d'apprentissage, les points,
    la série de connexions et les préférences de l'élève.

    Attributes:
        level: Niveau scolaire (CP1 à Tle).
        age: Âge de l'utilisateur (optionnel).
        avatar: Nom du fichier avatar (défaut default.png).
        preferred_learning_style: Style d'apprentissage préféré.
        total_points: Points totaux accumulés.
        streak_days: Nombre de jours consécutifs de connexion.
        last_login_date: Dernière date de connexion (pour le streak).
        created_at: Date de création du compte.
        updated_at: Date de dernière mise à jour.
    """

    LEVEL_CHOICES = [
        ("CP1", "CP1"),
        ("CP2", "CP2"),
        ("CE1", "CE1"),
        ("CE2", "CE2"),
        ("CM1", "CM1"),
        ("CM2", "CM2"),
        ("6e", "6e"),
        ("5e", "5e"),
        ("4e", "4e"),
        ("3e", "3e"),
        ("2nde", "2nde"),
        ("1ere", "1ère"),
        ("Tle", "Tle"),
    ]

    LEARNING_STYLE_CHOICES = [
        ("visual", "Visuel"),
        ("auditory", "Auditif"),
        ("kinesthetic", "Kinesthésique"),
        ("reading", "Lecture/Écriture"),
    ]

    level = models.CharField(
        max_length=10,
        choices=LEVEL_CHOICES,
        blank=True,
        null=True,
    )
    age = models.PositiveIntegerField(null=True, blank=True)
    avatar = models.CharField(max_length=50, default="default.png")
    preferred_learning_style = models.CharField(
        max_length=20,
        choices=LEARNING_STYLE_CHOICES,
        blank=True,
        null=True,
    )
    total_points = models.IntegerField(default=0)
    streak_days = models.IntegerField(default=0)
    last_login_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "core_user_profile"
        ordering = ["-created_at"]
        verbose_name = "Profil utilisateur"
        verbose_name_plural = "Profils utilisateurs"

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.email or '—'})"

    def update_streak(self):
        """
        Met à jour la série de jours consécutifs (streak_days).

        Incrémente streak_days si la dernière connexion était hier,
        sinon réinitialise à 1 si connexion aujourd'hui pour la première fois.
        """
        from datetime import date, timedelta

        today = date.today()
        if self.last_login_date is None:
            self.streak_days = 1
        elif self.last_login_date == today:
            pass
        elif self.last_login_date == today - timedelta(days=1):
            self.streak_days += 1
        else:
            self.streak_days = 1
        self.last_login_date = today
        self.save(update_fields=["streak_days", "last_login_date"])


# ---------------------------------------------------------------------------
# Subject
# ---------------------------------------------------------------------------

class Subject(models.Model):
    """
    Matière enseignée (ex: Mathématiques, Français).

    Attributes:
        name: Nom unique de la matière.
        description: Description de la matière.
        icon: Nom ou identifiant de l'icône.
        color: Code couleur hexadécimal (ex: #3498db).
        order: Ordre d'affichage.
        is_active: Indique si la matière est active.
        created_at: Date de création.
    """

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    icon = models.CharField(max_length=50)
    color = models.CharField(max_length=7, default="#3498db")
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "core_subject"
        ordering = ["order", "name"]
        verbose_name = "Matière"
        verbose_name_plural = "Matières"

    def __str__(self):
        return self.name


# ---------------------------------------------------------------------------
# Lesson
# ---------------------------------------------------------------------------

class Lesson(models.Model):
    """
    Leçon rattachée à une matière et un niveau.

    Attributes:
        subject: Matière concernée.
        level: Niveau scolaire (mêmes choix que UserProfile).
        title: Titre de la leçon.
        description: Résumé ou description courte.
        content: Contenu principal (texte/HTML).
        video_url: URL d'une vidéo associée (optionnel).
        difficulty: Niveau de difficulté (easy, medium, hard).
        order: Ordre dans la matière/niveau.
        estimated_duration: Durée estimée en minutes.
        prerequisites: Leçons prérequises (M2M vers self).
        is_published: Visible pour les élèves ou non.
        created_at: Date de création.
        updated_at: Date de dernière modification.
    """

    DIFFICULTY_CHOICES = [
        ("easy", "Facile"),
        ("medium", "Moyen"),
        ("hard", "Difficile"),
    ]

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="lessons",
    )
    level = models.CharField(
        max_length=10,
        choices=UserProfile.LEVEL_CHOICES,
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    content = models.TextField()
    video_url = models.URLField(null=True, blank=True)
    difficulty = models.CharField(
        max_length=10,
        choices=DIFFICULTY_CHOICES,
    )
    order = models.IntegerField(default=0)
    estimated_duration = models.IntegerField(help_text="Durée estimée en minutes")
    prerequisites = models.ManyToManyField(
        "self",
        symmetrical=False,
        blank=True,
        related_name="prerequisite_for",
    )
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "core_lesson"
        ordering = ["subject", "level", "order", "title"]
        verbose_name = "Leçon"
        verbose_name_plural = "Leçons"

    def __str__(self):
        return f"{self.title} ({self.get_level_display()})"


# ---------------------------------------------------------------------------
# Exercise
# ---------------------------------------------------------------------------

class Exercise(models.Model):
    """
    Exercice associé à une leçon.

    Attributes:
        lesson: Leçon parente.
        question: Énoncé de la question.
        type: Type d'exercice (QCM, TEXT, MATCH, ORDER, TRUEFALSE).
        options: Données d'options (JSON, optionnel).
        correct_answer: Réponse correcte (JSON).
        explanation: Explication de la réponse.
        difficulty: Niveau de difficulté.
        points: Points attribués en cas de bonne réponse.
        order: Ordre dans la leçon.
        hint: Indice (optionnel).
        image_url: URL d'une image (optionnel).
        created_at: Date de création.
    """

    TYPE_CHOICES = [
        ("QCM", "QCM"),
        ("TEXT", "Texte libre"),
        ("MATCH", "Association"),
        ("ORDER", "Ordre"),
        ("TRUEFALSE", "Vrai/Faux"),
    ]

    DIFFICULTY_CHOICES = [
        ("easy", "Facile"),
        ("medium", "Moyen"),
        ("hard", "Difficile"),
    ]

    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="exercises",
    )
    question = models.TextField()
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    options = models.JSONField(null=True, blank=True)
    correct_answer = models.JSONField()
    explanation = models.TextField()
    difficulty = models.CharField(
        max_length=10,
        choices=DIFFICULTY_CHOICES,
    )
    points = models.IntegerField(default=10)
    order = models.IntegerField(default=0)
    hint = models.TextField(null=True, blank=True)
    image_url = models.URLField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "core_exercise"
        ordering = ["lesson", "order"]
        verbose_name = "Exercice"
        verbose_name_plural = "Exercices"

    def __str__(self):
        q = self.question[:50] + "..." if len(self.question) > 50 else self.question
        return f"{self.lesson.title} — {q}"


# ---------------------------------------------------------------------------
# UserProgress
# ---------------------------------------------------------------------------

class UserProgress(models.Model):
    """
    Progression d'un utilisateur sur une leçon.

    Une seule entrée par (user, lesson) (unique_together).

    Attributes:
        user: Profil utilisateur.
        lesson: Leçon concernée.
        status: État (not_started, in_progress, completed, mastered).
        score: Score obtenu (0–100).
        attempts: Nombre de tentatives.
        time_spent: Temps passé en secondes.
        completed_at: Date de complétion (optionnel).
        last_accessed: Dernier accès (auto_now).
    """

    STATUS_CHOICES = [
        ("not_started", "Non commencé"),
        ("in_progress", "En cours"),
        ("completed", "Terminé"),
        ("mastered", "Maîtrisé"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="progress",
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="user_progress",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="not_started",
    )
    score = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True,
    )
    attempts = models.IntegerField(default=0)
    time_spent = models.IntegerField(default=0, help_text="Temps en secondes")
    completed_at = models.DateTimeField(null=True, blank=True)
    last_accessed = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "core_user_progress"
        ordering = ["user", "lesson"]
        verbose_name = "Progression"
        verbose_name_plural = "Progressions"
        unique_together = [["user", "lesson"]]

    def __str__(self):
        return f"{self.user} — {self.lesson.title} ({self.get_status_display()})"


# ---------------------------------------------------------------------------
# ExerciseAttempt
# ---------------------------------------------------------------------------

class ExerciseAttempt(models.Model):
    """
    Une tentative utilisateur sur un exercice.

    Attributes:
        user: Utilisateur.
        exercise: Exercice concerné.
        user_answer: Réponse soumise (JSON).
        is_correct: Indique si la réponse est correcte.
        score: Score de la tentative (0–100).
        error_category: Catégorie d'erreur si incorrect.
        time_taken: Temps passé en secondes.
        hint_used: Indique si un indice a été utilisé.
        created_at: Date de la tentative.
    """

    ERROR_CATEGORY_CHOICES = [
        ("calculation", "Calcul"),
        ("comprehension", "Compréhension"),
        ("carelessness", "Inattention"),
        ("method", "Méthode"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="attempts",
    )
    exercise = models.ForeignKey(
        Exercise,
        on_delete=models.CASCADE,
        related_name="attempts",
    )
    user_answer = models.JSONField()
    is_correct = models.BooleanField()
    score = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    error_category = models.CharField(
        max_length=20,
        choices=ERROR_CATEGORY_CHOICES,
        null=True,
        blank=True,
    )
    time_taken = models.IntegerField(help_text="Temps en secondes")
    hint_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "core_exercise_attempt"
        ordering = ["-created_at"]
        verbose_name = "Tentative d'exercice"
        verbose_name_plural = "Tentatives d'exercices"

    def __str__(self):
        return f"{self.user} — {self.exercise} ({'OK' if self.is_correct else 'KO'})"


# ---------------------------------------------------------------------------
# LearningPath
# ---------------------------------------------------------------------------

class LearningPath(models.Model):
    """
    Parcours adaptatif recommandé pour un utilisateur et une matière.

    Une entrée par (user, subject) (unique_together).

    Attributes:
        user: Utilisateur.
        subject: Matière.
        recommended_lessons: Liste (JSON) d'IDs ou données de leçons recommandées.
        weak_areas: Zones faibles (JSON).
        strong_areas: Zones fortes (JSON).
        last_updated: Dernière mise à jour (auto_now).
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="learning_paths",
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="learning_paths",
    )
    recommended_lessons = models.JSONField(default=list)
    weak_areas = models.JSONField(default=list)
    strong_areas = models.JSONField(default=list)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "core_learning_path"
        ordering = ["user", "subject"]
        verbose_name = "Parcours d'apprentissage"
        verbose_name_plural = "Parcours d'apprentissage"
        unique_together = [["user", "subject"]]

    def __str__(self):
        return f"{self.user} — {self.subject.name}"


# ---------------------------------------------------------------------------
# OfflineContent
# ---------------------------------------------------------------------------

class OfflineContent(models.Model):
    """
    Contenu téléchargé pour consultation hors ligne.

    Une entrée par (user, lesson) (unique_together).

    Attributes:
        user: Utilisateur.
        lesson: Leçon téléchargée.
        downloaded_at: Date de téléchargement.
        last_synced: Dernière synchronisation (optionnel).
        is_active: Contenu encore actif pour l'offline.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="offline_content",
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="offline_downloads",
    )
    downloaded_at = models.DateTimeField(auto_now_add=True)
    last_synced = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "core_offline_content"
        ordering = ["user", "-downloaded_at"]
        verbose_name = "Contenu hors ligne"
        verbose_name_plural = "Contenus hors ligne"
        unique_together = [["user", "lesson"]]

    def __str__(self):
        return f"{self.user} — {self.lesson.title} (offline)"


# ---------------------------------------------------------------------------
# PendingSync
# ---------------------------------------------------------------------------

class PendingSync(models.Model):
    """
    Donnée en attente de synchronisation (file de sync).

    Attributes:
        user: Utilisateur concerné.
        data_type: Type de donnée (chaîne libre, ex: 'progress', 'attempt').
        data_payload: Données à synchroniser (JSON).
        created_at: Date de création.
        synced: Indique si la synchro a été faite.
        synced_at: Date de synchronisation (optionnel).
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pending_syncs",
    )
    data_type = models.CharField(max_length=50)
    data_payload = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    synced = models.BooleanField(default=False)
    synced_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "core_pending_sync"
        ordering = ["-created_at"]
        verbose_name = "Synchronisation en attente"
        verbose_name_plural = "Synchronisations en attente"

    def __str__(self):
        return f"{self.user} — {self.data_type} ({'synced' if self.synced else 'pending'})"
