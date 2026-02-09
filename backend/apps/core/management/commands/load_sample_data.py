from django.core.management.base import BaseCommand
from django.db import transaction

from apps.core.models import Subject, Lesson, Exercise, UserProfile


class Command(BaseCommand):
    help = "Charge des données de test pour le tuteur intelligent"

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING("Chargement des données de test..."))

        with transaction.atomic():
            self.create_test_user()
            subjects = self.create_subjects()
            self.create_lessons(subjects)
            self.create_exercises()

        self.stdout.write(self.style.SUCCESS("\n✓ Données chargées avec succès !"))
        self.stdout.write(self.style.SUCCESS("Identifiants : eleve_test / password123"))

    def create_test_user(self):
        user, created = UserProfile.objects.get_or_create(
            username="eleve_test",
            defaults={
                "email": "eleve@test.com",
                "level": "CE2",
                "age": 9,
                "preferred_learning_style": "visual",
            },
        )
        if created:
            user.set_password("password123")
            user.save()
            self.stdout.write("  → Utilisateur test créé")
        else:
            self.stdout.write("  → Utilisateur test existe déjà")

    def create_subjects(self):
        subjects_data = [
            {
                "name": "Mathématiques",
                "description": "Nombres, calculs, géométrie et mesures",
                "icon": "calculator",
                "color": "#3498db",
                "order": 1,
            },
            {
                "name": "Français",
                "description": "Lecture, écriture, grammaire et orthographe",
                "icon": "book",
                "color": "#e74c3c",
                "order": 2,
            },
            {
                "name": "Sciences",
                "description": "Découverte du monde vivant et technologie",
                "icon": "flask",
                "color": "#2ecc71",
                "order": 3,
            },
        ]
        subjects = {}
        for data in subjects_data:
            subject, _ = Subject.objects.get_or_create(
                name=data["name"],
                defaults=data,
            )
            subjects[data["name"]] = subject
        self.stdout.write("  → 3 matières créées")
        return subjects

    def create_lessons(self, subjects):
        maths = subjects["Mathématiques"]
        francais = subjects["Français"]

        lessons_data = [
            {
                "subject": maths,
                "level": "CE2",
                "title": "Les tables de multiplication",
                "description": "Apprendre et maîtriser les tables de 1 à 10",
                "content": """# Les tables de multiplication

## Introduction
Les tables de multiplication sont des outils essentiels en mathématiques. Elles permettent de calculer rapidement des produits.

## Tables de 1 à 5
- 1 × 5 = 5
- 2 × 5 = 10
- 3 × 5 = 15
- 4 × 5 = 20
- 5 × 5 = 25

## Astuces
Pour la table de 9, utilise tes doigts !

## À retenir
Plus tu pratiques, plus ce sera facile.""",
                "difficulty": "medium",
                "order": 1,
                "estimated_duration": 30,
                "is_published": True,
            },
            {
                "subject": maths,
                "level": "CE2",
                "title": "Les fractions simples",
                "description": "Comprendre les fractions : moitié, tiers, quart",
                "content": """# Les fractions simples

## Qu'est-ce qu'une fraction ?
Une fraction représente une partie d'un tout.

## La moitié (1/2)
Si tu coupes une pizza en 2 parts égales, chaque part est une moitié.

## Le quart (1/4)
4 parts égales dans un tout.

## Exercices pratiques
Nous allons pratiquer avec des exemples concrets.""",
                "difficulty": "medium",
                "order": 2,
                "estimated_duration": 45,
                "is_published": True,
            },
            {
                "subject": maths,
                "level": "CE2",
                "title": "La division",
                "description": "Apprendre à diviser des nombres entiers",
                "content": """# La division

## Principe de base
La division est l'opération inverse de la multiplication.

## Exemple
12 ÷ 3 = 4 car 3 × 4 = 12

## Division avec reste
15 ÷ 4 = 3 reste 3

## Méthode
1. Combien de fois le diviseur entre dans le dividende ?
2. Calculer le reste""",
                "difficulty": "hard",
                "order": 3,
                "estimated_duration": 40,
                "is_published": True,
            },
            {
                "subject": francais,
                "level": "CE2",
                "title": "Les accords sujet-verbe",
                "description": "Accorder correctement le verbe avec son sujet",
                "content": """# Les accords sujet-verbe

## Règle de base
Le verbe s'accorde avec son sujet en personne et en nombre.

## Exemples
- Je mange (singulier)
- Nous mangeons (pluriel)

## Cas particuliers
Attention aux sujets inversés !""",
                "difficulty": "medium",
                "order": 1,
                "estimated_duration": 35,
                "is_published": True,
            },
        ]
        for data in lessons_data:
            Lesson.objects.get_or_create(
                subject=data["subject"],
                level=data["level"],
                title=data["title"],
                defaults=data,
            )
        self.stdout.write("  → 4 leçons créées")

    def create_exercises(self):
        lesson_tables = Lesson.objects.get(
            subject__name="Mathématiques",
            level="CE2",
            title="Les tables de multiplication",
        )
        lesson_fractions = Lesson.objects.get(
            subject__name="Mathématiques",
            level="CE2",
            title="Les fractions simples",
        )

        exercises_data = [
            {
                "lesson": lesson_tables,
                "question": "Combien fait 7 × 8 ?",
                "type": "QCM",
                "options": ["54", "56", "58", "64"],
                "correct_answer": 1,
                "explanation": "7 × 8 = 56. Astuce : 7 × 7 = 49, puis ajoute 7.",
                "difficulty": "medium",
                "points": 10,
                "order": 1,
                "hint": "Pense à 7 × 7 = 49",
            },
            {
                "lesson": lesson_tables,
                "question": "Combien fait 9 × 6 ?",
                "type": "QCM",
                "options": ["52", "54", "56", "48"],
                "correct_answer": 1,
                "explanation": "9 × 6 = 54. Tu peux faire (10 × 6) - 6 = 60 - 6 = 54",
                "difficulty": "medium",
                "points": 10,
                "order": 2,
                "hint": "Utilise la table de 10 !",
            },
            {
                "lesson": lesson_tables,
                "question": "Quelle est la table de 5 ?",
                "type": "TEXT",
                "options": None,
                "correct_answer": "5, 10, 15, 20, 25, 30, 35, 40, 45, 50",
                "explanation": "La table de 5 : tous les multiples se terminent par 0 ou 5",
                "difficulty": "easy",
                "points": 15,
                "order": 3,
            },
            {
                "lesson": lesson_tables,
                "question": "12 est-il un multiple de 3 ?",
                "type": "TRUEFALSE",
                "options": None,
                "correct_answer": "true",
                "explanation": "Oui ! 12 = 3 × 4, donc 12 est bien un multiple de 3.",
                "difficulty": "easy",
                "points": 5,
                "order": 4,
            },
            {
                "lesson": lesson_tables,
                "question": "Associe chaque multiplication à son résultat",
                "type": "MATCH",
                "options": {"3 × 4": "12", "5 × 6": "30", "7 × 2": "14"},
                "correct_answer": {"3 × 4": "12", "5 × 6": "30", "7 × 2": "14"},
                "explanation": "3×4=12, 5×6=30, 7×2=14",
                "difficulty": "medium",
                "points": 15,
                "order": 5,
            },
            {
                "lesson": lesson_fractions,
                "question": "Quelle fraction représente la moitié ?",
                "type": "QCM",
                "options": ["1/3", "1/2", "1/4", "2/3"],
                "correct_answer": 1,
                "explanation": "1/2 signifie 1 part sur 2, donc la moitié.",
                "difficulty": "easy",
                "points": 10,
                "order": 1,
            },
            {
                "lesson": lesson_fractions,
                "question": "Si tu partages une pizza en 4 parts égales, chaque part est ?",
                "type": "QCM",
                "options": ["1/2", "1/3", "1/4", "1/5"],
                "correct_answer": 2,
                "explanation": "Chaque part est 1/4 (un quart) de la pizza.",
                "difficulty": "easy",
                "points": 10,
                "order": 2,
            },
            {
                "lesson": lesson_fractions,
                "question": "3/4 est plus grand que 1/2",
                "type": "TRUEFALSE",
                "options": None,
                "correct_answer": "true",
                "explanation": "Vrai ! 3/4 = 0.75 et 1/2 = 0.5, donc 3/4 > 1/2",
                "difficulty": "medium",
                "points": 10,
                "order": 3,
            },
        ]
        for data in exercises_data:
            Exercise.objects.get_or_create(
                lesson=data["lesson"],
                question=data["question"],
                defaults=data,
            )
        self.stdout.write("  → 8 exercices créés")
