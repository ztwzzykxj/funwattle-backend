"""
Unit tests for FunWattle API
Run with: python manage.py test
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from controller.models import User, Profile, Learning_Unit, Exercise


class AuthAPITestCase(APITestCase):
    """Test authentication endpoints"""
    
    def setUp(self):
        self.client = APIClient()
    
    def test_register_parent(self):
        """Test parent registration"""
        data = {
            'email': 'parent@test.com',
            'password': 'testpass123',
            'user_type': 'parent'
        }
        response = self.client.post('/api/auth/register/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('id', response.data)
        self.assertEqual(response.data['email'], 'parent@test.com')
    
    def test_register_duplicate_email(self):
        """Test duplicate email registration fails"""
        data = {
            'email': 'duplicate@test.com',
            'password': 'testpass123',
            'user_type': 'parent'
        }
        self.client.post('/api/auth/register/', data)
        response = self.client.post('/api/auth/register/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_login_success(self):
        """Test successful login"""
        # First register
        self.client.post('/api/auth/register/', {
            'email': 'login@test.com',
            'password': 'testpass123',
            'user_type': 'parent'
        })
        
        # Then login
        response = self.client.post('/api/auth/login/', {
            'email': 'login@test.com',
            'password': 'testpass123'
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)
        self.assertIn('user_id', response.data)
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = self.client.post('/api/auth/login/', {
            'email': 'nonexist@test.com',
            'password': 'wrongpass'
        })
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class ContentAPITestCase(APITestCase):
    """Test learning content endpoints"""
    
    def setUp(self):
        self.client = APIClient()
        # Create a test user (using create() instead of create_user())
        self.user = User.objects.create(
            email='content@test.com',
            user_type='parent'
        )
    
    def test_list_learning_units_empty(self):
        """Test listing learning units when none exist"""
        response = self.client.get('/api/content/learning_units/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['learning_units'], [])


class ExerciseAPITestCase(APITestCase):
    """Test exercise endpoints"""
    
    def setUp(self):
        self.client = APIClient()
    
    def test_assess_speech_placeholder(self):
        """Test speech assessment returns placeholder"""
        response = self.client.post('/api/speech/assess/', {
            'profile_id': 'test-profile-id',
            'exercise_id': 'test-exercise-id',
            'expected_text': 'hello'
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('success', response.data)
        self.assertIn('assessment', response.data)


class ModelTestCase(TestCase):
    """Test database models"""
    
    def test_create_user(self):
        """Test user creation"""
        user = User.objects.create(
            email='model@test.com',
            user_type='parent'
        )
        self.assertEqual(user.email, 'model@test.com')
        self.assertEqual(user.user_type, 'parent')
    
    def test_create_profile(self):
        """Test profile creation"""
        user = User.objects.create(
            email='profile@test.com',
            user_type='parent'
        )
        profile = Profile.objects.create(
            profile_type='child',
            name='Test Child',
            coins=100
        )
        self.assertEqual(profile.name, 'Test Child')
        self.assertEqual(profile.coins, 100)
