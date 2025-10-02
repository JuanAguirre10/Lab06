from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from rest_framework.reverse import reverse
from .models import Quiz, Question, Choice
from .serializers import (
    QuizSerializer, QuizDetailSerializer, AnswerSerializer,
    QuestionSerializer, ChoiceSerializer
)
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from django.shortcuts import render, get_object_or_404

@api_view(['GET'])
def api_root(request, format=None):
    return Response({
        'message': 'Quiz AI API',
        'version': '1.0',
        'description': 'Sistema de gestión de quizzes',
        'endpoints': {
            'quizzes': reverse('quiz-list', request=request, format=format),
        }
    })

class QuizViewSet(viewsets.ModelViewSet):
    queryset = Quiz.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'title']
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return QuizDetailSerializer
        return QuizSerializer
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def validate(self, request, pk=None):
        quiz = self.get_object()
        
        serializer = AnswerSerializer(data=request.data.get('answers', []), many=True)
        if not serializer.is_valid():
            return Response({
                'error': 'Formato de respuesta inválido',
                'details': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        answers = serializer.validated_data
        results = []
        correct_count = 0
        
        for answer in answers:
            question_id = answer['question_id']
            choice_id = answer['choice_id']
            
            try:
                question = Question.objects.get(id=question_id, quiz=quiz)
                choice = Choice.objects.get(id=choice_id, question=question)
                
                is_correct = choice.is_correct
                if is_correct:
                    correct_count += 1
                
                results.append({
                    'question_id': question_id,
                    'question_text': question.text,
                    'choice_id': choice_id,
                    'choice_text': choice.text,
                    'is_correct': is_correct
                })
            except (Question.DoesNotExist, Choice.DoesNotExist):
                results.append({
                    'question_id': question_id,
                    'error': 'Pregunta u opción no encontrada'
                })
        
        total = len(results)
        percentage = round((correct_count / total) * 100, 2) if total > 0 else 0
        
        if percentage >= 90:
            grade = 'A'
        elif percentage >= 80:
            grade = 'B'
        elif percentage >= 70:
            grade = 'C'
        elif percentage >= 60:
            grade = 'D'
        else:
            grade = 'F'
        
        return Response({
            'quiz_id': quiz.id,
            'quiz_title': quiz.title,
            'total_questions': total,
            'correct_answers': correct_count,
            'incorrect_answers': total - correct_count,
            'score': f"{correct_count}/{total}",
            'percentage': percentage,
            'grade': grade,
            'results': results
        })

class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer

class ChoiceViewSet(viewsets.ModelViewSet):
    queryset = Choice.objects.all()
    serializer_class = ChoiceSerializer

def quiz_home(request):
    """Vista para la página de inicio"""
    quizzes = Quiz.objects.all().order_by('-created_at')
    
    # Agregar contador de preguntas a cada quiz
    quizzes_data = []
    for quiz in quizzes:
        quizzes_data.append({
            'id': quiz.id,
            'title': quiz.title,
            'description': quiz.description,
            'category': quiz.category,
            'duration_minutes': quiz.duration_minutes,
            'created_by': quiz.created_by,
            'questions_count': quiz.questions.count()
        })
    
    return render(request, 'quiz/home.html', {'quizzes': quizzes_data})

def quiz_detail_view(request, pk):
    """Vista para el detalle del quiz"""
    quiz = get_object_or_404(Quiz, pk=pk)
    questions = quiz.questions.prefetch_related('choices').all()
    return render(request, 'quiz/quiz_detail.html', {
        'quiz': quiz,
        'questions': questions,
        'questions_count': questions.count()  # ← AGREGAR ESTA LÍNEA
    })