"""
Fonctions utilitaires pour la correction et l'analyse des exercices.
"""

import re
from difflib import SequenceMatcher
from typing import Any

from .models import Exercise, ExerciseAttempt, LearningPath, Lesson, UserProgress


def normalize_text(text: str) -> str:
    """
    Normalise un texte pour la comparaison : minuscules, sans ponctuation, espaces unifiés.

    Args:
        text: Chaîne à normaliser.

    Returns:
        Texte normalisé (minuscules, ponctuation supprimée, espaces multiples réduits).

    Example:
        >>> normalize_text("  Bonjour,   le monde !  ")
        'bonjour le monde'
    """
    if not text or not isinstance(text, str):
        return ""
    s = text.lower().strip()
    s = re.sub(r"[^\w\s]", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def similarity_score(text1: str, text2: str) -> float:
    """
    Calcule un score de similarité entre deux textes (0 à 1) via SequenceMatcher.

    Args:
        text1: Premier texte.
        text2: Second texte.

    Returns:
        Score entre 0 (aucune similarité) et 1 (identique).

    Example:
        >>> similarity_score("hello world", "hello world")
        1.0
        >>> similarity_score("hello", "helo")
        0.888...
    """
    if not text1 and not text2:
        return 1.0
    if not text1 or not text2:
        return 0.0
    n1, n2 = normalize_text(str(text1)), normalize_text(str(text2))
    if not n1 and not n2:
        return 1.0
    if not n1 or not n2:
        return 0.0
    return SequenceMatcher(None, n1, n2).ratio()


def _normalize_value(val: Any) -> Any:
    """Normalise une valeur pour comparaison (str en minuscules, nombres inchangés)."""
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return val
    if isinstance(val, str):
        return normalize_text(val)
    if isinstance(val, list):
        return [_normalize_value(v) for v in val]
    if isinstance(val, dict):
        return {str(k): _normalize_value(v) for k, v in val.items()}
    return val


def correct_exercise(exercise: Exercise, user_answer: Any) -> dict:
    """
    Corrige une réponse utilisateur pour un exercice et retourne le résultat.

    Args:
        exercise: Instance Exercise (avec type, correct_answer, explanation).
        user_answer: Réponse soumise par l'utilisateur (type dépend du type d'exercice).

    Returns:
        Dict avec is_correct (bool), score (float 0-100), explanation (str),
        et correct_answer (Any) uniquement si la réponse est fausse.

    Example:
        >>> ex = Exercise(type='QCM', correct_answer=0, explanation='C’est A.')
        >>> correct_exercise(ex, 0)
        {'is_correct': True, 'score': 100.0, 'explanation': "C'est A."}
    """
    correct = exercise.correct_answer
    explanation = exercise.explanation or ""
    result = {
        "is_correct": False,
        "score": 0.0,
        "explanation": explanation,
    }

    ex_type = (exercise.type or "").upper()

    if ex_type == "QCM":
        # Index (int) ou valeur normalisée
        if isinstance(correct, int):
            ok = user_answer == correct
        else:
            norm_user = _normalize_value(user_answer)
            norm_correct = _normalize_value(correct)
            ok = norm_user == norm_correct
        result["is_correct"] = ok
        result["score"] = 100.0 if ok else 0.0
        if not ok:
            result["correct_answer"] = correct

    elif ex_type == "TEXT":
        user_str = str(user_answer).strip() if user_answer is not None else ""
        correct_str = str(correct).strip() if correct is not None else ""
        sim = similarity_score(user_str, correct_str)
        if sim >= 0.9:
            result["score"] = 100.0
            result["is_correct"] = True
        elif sim >= 0.7:
            result["score"] = 80.0
            result["is_correct"] = False
            result["correct_answer"] = correct
        elif sim >= 0.5:
            result["score"] = 50.0
            result["is_correct"] = False
            result["correct_answer"] = correct
        else:
            result["score"] = 0.0
            result["is_correct"] = False
            result["correct_answer"] = correct

    elif ex_type == "TRUEFALSE":
        norm_user = _normalize_value(user_answer)
        norm_correct = _normalize_value(correct)
        ok = norm_user == norm_correct
        result["is_correct"] = ok
        result["score"] = 100.0 if ok else 0.0
        if not ok:
            result["correct_answer"] = correct

    elif ex_type == "MATCH":
        # Dictionnaire clé -> valeur : comparer clé par clé
        if not isinstance(correct, dict) or not isinstance(user_answer, dict):
            result["is_correct"] = False
            result["correct_answer"] = correct
            return result
        keys = set(correct.keys()) | set(user_answer.keys())
        if not keys:
            result["is_correct"] = True
            result["score"] = 100.0
            return result
        nb_ok = sum(
            1 for k in keys if _normalize_value(user_answer.get(k)) == _normalize_value(correct.get(k))
        )
        result["score"] = round(100.0 * nb_ok / len(keys), 2)
        result["is_correct"] = result["score"] >= 100.0
        if not result["is_correct"]:
            result["correct_answer"] = correct

    elif ex_type == "ORDER":
        # Ordre exact des listes
        c_list = list(correct) if isinstance(correct, (list, tuple)) else [correct]
        u_list = list(user_answer) if isinstance(user_answer, (list, tuple)) else [user_answer]
        ok = len(u_list) == len(c_list) and all(
            _normalize_value(u) == _normalize_value(c) for u, c in zip(u_list, c_list)
        )
        result["is_correct"] = ok
        result["score"] = 100.0 if ok else 0.0
        if not ok:
            result["correct_answer"] = correct

    else:
        # Fallback : comparaison normalisée
        ok = _normalize_value(user_answer) == _normalize_value(correct)
        result["is_correct"] = ok
        result["score"] = 100.0 if ok else 0.0
        if not ok:
            result["correct_answer"] = correct

    return result


def _is_numeric_close(a: Any, b: Any, rel_tol: float = 0.1) -> bool:
    """Retourne True si a et b sont des nombres proches (relative tolerance)."""
    try:
        x = float(a) if a is not None else None
        y = float(b) if b is not None else None
        if x is None or y is None:
            return False
        if x == y:
            return True
        return abs(x - y) / max(abs(x), abs(y), 1e-9) <= rel_tol
    except (TypeError, ValueError):
        return False


def analyze_errors(user, exercise: Exercise, is_correct: bool, user_answer: Any) -> str | None:
    """
    Analyse les erreurs pour catégoriser : carelessness, calculation, method, comprehension.

    Args:
        user: Utilisateur (instance UserProfile).
        exercise: Exercice concerné.
        is_correct: Indique si la réponse était correcte.
        user_answer: Réponse soumise par l'utilisateur.

    Returns:
        Catégorie d'erreur ('carelessness', 'calculation', 'method', 'comprehension')
        ou None si la réponse est correcte.

    Example:
        >>> analyze_errors(user, exercise, False, "42")
        'calculation'
    """
    if is_correct:
        return None

    lesson = exercise.lesson
    last_attempts = (
        ExerciseAttempt.objects.filter(
            user=user,
            exercise__lesson=lesson,
        )
        .order_by("-created_at")[:5]
        .select_related("exercise")
    )
    last_attempts = list(last_attempts)

    # Déjà réussi ce même exercice avant -> inattention
    for att in last_attempts:
        if att.exercise_id == exercise.id and att.is_correct:
            return "carelessness"

    # Erreur numérique proche de la bonne réponse
    correct = exercise.correct_answer
    if _is_numeric_close(user_answer, correct):
        return "calculation"

    # Taux d'erreur > 70 % sur les dernières tentatives
    if len(last_attempts) >= 3:
        wrong = sum(1 for a in last_attempts if not a.is_correct)
        if wrong / len(last_attempts) > 0.7:
            return "method"

    return "comprehension"


# ---------------------------------------------------------------------------
# Adaptation (difficulté et parcours)
# ---------------------------------------------------------------------------

WEAK_THRESHOLD = 50
MASTERY_THRESHOLD = 80


def adapt_difficulty(user, lesson: Lesson, current_score: float) -> dict:
    """
    Ajuste la difficulté recommandée selon les 10 dernières tentatives sur la leçon.

    Args:
        user: Utilisateur (UserProfile).
        lesson: Leçon concernée.
        current_score: Score de la tentative courante.

    Returns:
        Dict avec difficulty_adjusted, new_difficulty, reason, recommended_actions,
        next_exercises (liste de {id, question}).

    Example:
        >>> adapt_difficulty(user, lesson, 45.0)
        {'difficulty_adjusted': True, 'new_difficulty': 'easy', ...}
    """
    last_attempts = (
        ExerciseAttempt.objects.filter(
            user=user,
            exercise__lesson=lesson,
        )
        .order_by("-created_at")[:10]
        .values_list("score", flat=True)
    )
    scores = list(last_attempts)
    if scores:
        avg_score = sum(scores) / len(scores)
    else:
        avg_score = current_score

    result = {
        "difficulty_adjusted": False,
        "new_difficulty": lesson.difficulty,
        "reason": "",
        "recommended_actions": [],
        "next_exercises": [],
    }

    if avg_score < WEAK_THRESHOLD:
        result["difficulty_adjusted"] = True
        result["new_difficulty"] = "easy"
        result["reason"] = "Score moyen faible : renforcement des bases recommandé."
        result["recommended_actions"] = [
            "Réviser les prérequis",
            "Exercices guidés",
            "Revoir leçon",
        ]
        qs = lesson.exercises.filter(difficulty="easy").order_by("order")[:5]
        result["next_exercises"] = [{"id": e.id, "question": e.question[:100]} for e in qs]
    elif avg_score > MASTERY_THRESHOLD:
        result["difficulty_adjusted"] = True
        result["new_difficulty"] = "hard"
        result["reason"] = "Très bon score : passage aux exercices avancés."
        result["recommended_actions"] = [
            "Exercices avancés",
            "Concepts complexes",
        ]
        qs = lesson.exercises.filter(difficulty="hard").order_by("order")[:5]
        result["next_exercises"] = [{"id": e.id, "question": e.question[:100]} for e in qs]
    else:
        result["reason"] = "Difficulté maintenue."
        result["next_exercises"] = []

    return result


def generate_learning_path(user, subject) -> list:
    """
    Génère le parcours d'apprentissage pour (user, subject) et met à jour LearningPath.

    Identifie leçons complétées, zones faibles (score < 50), zones fortes (score >= 80).
    Priorité 'urgent' pour révision des zones faibles, 'normal' pour la suite du programme.

    Args:
        user: Utilisateur (UserProfile).
        subject: Matière (Subject).

    Returns:
        Liste d'au plus 10 éléments : {lesson_id, title, difficulty, priority, reason, type}.

    Example:
        >>> generate_learning_path(user, subject)
        [{'lesson_id': 1, 'title': '...', 'priority': 'urgent', ...}, ...]
    """
    path, _ = LearningPath.objects.get_or_create(
        user=user,
        subject=subject,
        defaults={
            "recommended_lessons": [],
            "weak_areas": [],
            "strong_areas": [],
        },
    )

    progress_list = (
        UserProgress.objects.filter(user=user, lesson__subject=subject)
        .select_related("lesson")
        .order_by("lesson__order")
    )
    completed_lesson_ids = {
        p.lesson_id for p in progress_list if p.status in ("completed", "mastered")
    }
    weak_areas = [
        p.lesson_id for p in progress_list if p.score is not None and p.score < WEAK_THRESHOLD
    ]
    strong_areas = [
        p.lesson_id for p in progress_list if p.score is not None and p.score >= MASTERY_THRESHOLD
    ]

    path.weak_areas = weak_areas
    path.strong_areas = strong_areas
    path.save(update_fields=["weak_areas", "strong_areas"])

    recommended = []
    user_level = getattr(user, "level", None)
    if user_level:
        lessons_qs = list(
            Lesson.objects.filter(
                subject=subject, is_published=True, level=user_level
            ).order_by("order")
        )
    else:
        lessons_qs = list(
            Lesson.objects.filter(subject=subject, is_published=True).order_by("order")
        )

    weak_set = set(weak_areas)
    for lesson in lessons_qs:
        if lesson.id in completed_lesson_ids:
            continue
        if lesson.id in weak_set:
            recommended.append({
                "lesson_id": lesson.id,
                "title": lesson.title,
                "difficulty": lesson.difficulty,
                "priority": "urgent",
                "reason": "Révision zone faible",
                "type": "revision",
            })
        else:
            recommended.append({
                "lesson_id": lesson.id,
                "title": lesson.title,
                "difficulty": lesson.difficulty,
                "priority": "normal",
                "reason": "Suite du programme",
                "type": "next",
            })
        if len(recommended) >= 10:
            break

    path.recommended_lessons = [
        {"lesson_id": r["lesson_id"], "title": r["title"], "priority": r["priority"]}
        for r in recommended
    ]
    path.save(update_fields=["recommended_lessons"])

    return recommended
