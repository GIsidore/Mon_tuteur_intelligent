from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Subject, Lesson, Exercise
from .serializers import (
    SubjectSerializer, SubjectListSerializer,
    LessonSerializer, LessonListSerializer,
    ExerciseSerializer
)


class SubjectViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Subject.objects.all()
    permission_classes = []  # ✅ MODIFIÉ
    
    def get_serializer_class(self):
        if self.action == 'list':
            return SubjectListSerializer
        return SubjectSerializer
    
    @action(detail=True, methods=['get'])
    def lessons(self, request, pk=None):
        """Récupérer toutes les leçons d'une matière"""
        subject = self.get_object()
        lessons = subject.lessons.all()
        serializer = LessonListSerializer(lessons, many=True)
        return Response(serializer.data)


class LessonViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Lesson.objects.all()
    permission_classes = []  # ✅ MODIFIÉ
    
    def get_serializer_class(self):
        if self.action == 'list':
            return LessonListSerializer
        return LessonSerializer
    
    @action(detail=True, methods=['get'])
    def exercises(self, request, pk=None):
        """Récupérer tous les exercices d'une leçon"""
        lesson = self.get_object()
        exercises = lesson.exercises.all()
        serializer = ExerciseSerializer(exercises, many=True)
        return Response(serializer.data)


class ExerciseViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Exercise.objects.all()
    serializer_class = ExerciseSerializer
    permission_classes = []  # ✅ MODIFIÉ
    
    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        """Soumettre les réponses d'un exercice"""
        exercise = self.get_object()
        user_answers = request.data.get('answers', {})
        
        results = []
        score = 0
        total_questions = exercise.questions.count()
        
        for question in exercise.questions.all():
            question_id = str(question.id)
            user_answer_id = user_answers.get(question_id)
            
            correct_answer = question.answers.filter(is_correct=True).first()
            user_answer = question.answers.filter(id=user_answer_id).first() if user_answer_id else None
            
            is_correct = user_answer and user_answer.is_correct
            if is_correct:
                score += 1
            
            results.append({
                'question_id': question.id,
                'question_text': question.question_text,
                'user_answer': user_answer.answer_text if user_answer else None,
                'correct_answer': correct_answer.answer_text if correct_answer else None,
                'is_correct': is_correct,
                'explanation': correct_answer.explanation if correct_answer else None
            })
        
        percentage = (score / total_questions * 100) if total_questions > 0 else 0
        
        return Response({
            'score': score,
            'total': total_questions,
            'percentage': round(percentage, 2),
            'results': results
        })
