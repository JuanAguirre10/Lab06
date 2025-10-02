from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    QuizViewSet, QuestionViewSet, ChoiceViewSet, 
    api_root, quiz_home, quiz_detail_view
)

router = DefaultRouter()
router.register(r'quizzes', QuizViewSet)
router.register(r'questions', QuestionViewSet)
router.register(r'choices', ChoiceViewSet)

urlpatterns = [
    # Rutas de templates HTML
    path('', quiz_home, name='quiz_home'),
    path('quiz/<int:pk>/', quiz_detail_view, name='quiz_detail'),
    
    # API Root
    path('api/', api_root, name='api-root'),
    
    # Rutas del router API
    path('api/', include(router.urls)),
]