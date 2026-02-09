from rest_framework import serializers
from .models import Subject, Lesson, Exercise, Question, Answer


class AnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Answer
        fields = ['id', 'answer_text', 'is_correct', 'explanation']


class QuestionSerializer(serializers.ModelSerializer):
    answers = AnswerSerializer(many=True, read_only=True)
    
    class Meta:
        model = Question
        fields = ['id', 'question_text', 'order', 'answers']


class ExerciseSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)
    
    class Meta:
        model = Exercise
        fields = ['id', 'title', 'description', 'exercise_type', 'order', 'points', 'questions']


class ExerciseListSerializer(serializers.ModelSerializer):
    """Version simplifiée pour les listes"""
    class Meta:
        model = Exercise
        fields = ['id', 'title', 'description', 'exercise_type', 'order', 'points']


class LessonSerializer(serializers.ModelSerializer):
    exercises = ExerciseListSerializer(many=True, read_only=True)
    
    class Meta:
        model = Lesson
        fields = ['id', 'title', 'description', 'content', 'order', 'duration_minutes', 'exercises']


class LessonListSerializer(serializers.ModelSerializer):
    """Version simplifiée pour les listes"""
    exercises_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Lesson
        fields = ['id', 'title', 'description', 'order', 'duration_minutes', 'exercises_count']
    
    def get_exercises_count(self, obj):
        return obj.exercises.count()


class SubjectSerializer(serializers.ModelSerializer):
    lessons = LessonListSerializer(many=True, read_only=True)
    lessons_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Subject
        fields = ['id', 'name', 'code', 'description', 'icon', 'color', 'level', 'lessons_count', 'lessons']
    
    def get_lessons_count(self, obj):
        return obj.lessons.count()


class SubjectListSerializer(serializers.ModelSerializer):
    """Version simplifiée pour les listes"""
    lessons_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Subject
        fields = ['id', 'name', 'code', 'description', 'icon', 'color', 'level', 'lessons_count']
    
    def get_lessons_count(self, obj):
        return obj.lessons.count()
