from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status

from .models import UserProfile, Subject, Lesson, Exercise
from .utils import correct_exercise, normalize_text


class AuthenticationTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.register_url = reverse("register")
        self.login_url = reverse("login")

        self.user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpass123",
            "password_confirm": "testpass123",
            "level": "CE2",
            "age": 9,
        }

    def test_user_registration(self):
        """Test inscription utilisateur"""
        response = self.client.post(
            self.register_url, self.user_data, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("tokens", response.data)
        self.assertIn("user", response.data)

    def test_user_login(self):
        """Test connexion utilisateur"""
        user = UserProfile.objects.create_user(
            username="testuser",
            password="testpass123",
            level="CE2",
        )

        response = self.client.post(
            self.login_url,
            {
                "username": "testuser",
                "password": "testpass123",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("tokens", response.data)


class UtilsTestCase(TestCase):
    def test_normalize_text(self):
        """Test normalisation de texte"""
        text = "  Bonjour, le Monde!  "
        normalized = normalize_text(text)
        self.assertEqual(normalized, "bonjour le monde")

    def test_correct_exercise_qcm(self):
        """Test correction QCM"""
        subject = Subject.objects.create(
            name="Test",
            description="Matière test",
            icon="test",
            color="#000",
        )
        lesson = Lesson.objects.create(
            subject=subject,
            level="CE2",
            title="Test",
            description="Leçon test",
            content="Test",
            difficulty="medium",
            estimated_duration=10,
        )
        exercise = Exercise.objects.create(
            lesson=lesson,
            question="Test ?",
            type="QCM",
            options=["A", "B", "C"],
            correct_answer=1,
            explanation="Test",
            difficulty="medium",
            points=10,
        )

        result = correct_exercise(exercise, 1)
        self.assertTrue(result["is_correct"])
        self.assertEqual(result["score"], 100)

        result = correct_exercise(exercise, 0)
        self.assertFalse(result["is_correct"])
        self.assertEqual(result["score"], 0)


class APIEndpointsTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = UserProfile.objects.create_user(
            username="testuser",
            password="testpass123",
            level="CE2",
        )

        response = self.client.post(
            reverse("login"),
            {"username": "testuser", "password": "testpass123"},
            format="json",
        )
        self.token = response.data["tokens"]["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.token}")

    def test_get_subjects(self):
        """Test récupération matières"""
        Subject.objects.create(
            name="Maths",
            description="Mathématiques",
            icon="calc",
            color="#000",
        )

        response = self.client.get(reverse("subject-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_lessons(self):
        """Test récupération leçons"""
        subject = Subject.objects.create(
            name="Maths",
            description="Mathématiques",
            icon="calc",
            color="#000",
        )
        Lesson.objects.create(
            subject=subject,
            level="CE2",
            title="Test Lesson",
            description="Description test",
            content="Content",
            difficulty="medium",
            estimated_duration=30,
            is_published=True,
        )

        response = self.client.get(reverse("lesson-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
