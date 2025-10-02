from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Quiz, Question, Choice

class QuizAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        self.quiz = Quiz.objects.create(
            title='Test Quiz',
            description='Test Description',
            category='Test',
            duration_minutes=10,
            created_by=self.user
        )
        
        self.question = Question.objects.create(
            quiz=self.quiz,
            text='Test Question?'
        )
        
        self.correct_choice = Choice.objects.create(
            question=self.question,
            text='Correct Answer',
            is_correct=True
        )
        
        self.incorrect_choice = Choice.objects.create(
            question=self.question,
            text='Incorrect Answer',
            is_correct=False
        )
    
    def test_list_quizzes(self):
        response = self.client.get('/api/quizzes/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_create_quiz(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/quizzes/', {
            'title': 'New Quiz',
            'description': 'New Description',
            'category': 'New',
            'duration_minutes': 20
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Quiz.objects.count(), 2)
    
    def test_get_quiz_detail(self):
        response = self.client.get(f'/api/quizzes/{self.quiz.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Test Quiz')
        self.assertEqual(len(response.data['questions']), 1)
    
    def test_submit_correct_answer(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(f'/api/quizzes/{self.quiz.id}/validate/', {
            'answers': [
                {'question_id': self.question.id, 'choice_id': self.correct_choice.id}
            ]
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['correct_answers'], 1)
        self.assertEqual(response.data['percentage'], 100.0)
        self.assertEqual(response.data['grade'], 'A')
    
    def test_submit_incorrect_answer(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(f'/api/quizzes/{self.quiz.id}/validate/', {
            'answers': [
                {'question_id': self.question.id, 'choice_id': self.incorrect_choice.id}
            ]
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['correct_answers'], 0)
        self.assertEqual(response.data['percentage'], 0.0)
        self.assertEqual(response.data['grade'], 'F')
    
    def test_search_quizzes(self):
        response = self.client.get('/api/quizzes/?search=Test')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_filter_by_category(self):
        response = self.client.get('/api/quizzes/?category=Test')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)