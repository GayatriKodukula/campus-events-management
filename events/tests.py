from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
import datetime
from .models import User, Event, EventRegistration, Notification
from .forms import StudentSignUpForm, AdminSignUpForm, EventRegistrationForm
from .ml_engine import EventRecommender, AttendancePredictor


class CollegeEventSystemTests(TestCase):
    def setUp(self):
        self.client = Client()
        # Admin user
        self.admin_user = User.objects.create_user(
            username='admin_test',
            email='admin@hitam.org',
            password='password123',
            role='admin',
            is_staff=True
        )

        # Student user
        self.student = User.objects.create_user(
            username='23e51a6622',
            email='23e51a6622@hitam.org',
            password='password123',
            role='student',
            roll_no='23E51A6622',
            branch='CSM',
            college='HITAM',
            interests=['AI_ML', 'HACKATHON']
        )

        # Sample event
        self.event = Event.objects.create(
            title='AI Summit 2025',
            category='AI_ML',
            date=timezone.now() + datetime.timedelta(days=5),
            venue='Auditorium 1',
            description='A deep dive into modern artificial intelligence.',
            tags='#AI_ML, #Summit',
            seats_available=50,
            pros='Hands-on AI experience.',
            cons='Intense schedule.',
            created_by=self.admin_user
        )

    def test_authorized_email_signup_validation(self):
        """Test that only authorized college domains (@hitam.org) are accepted."""
        # Unauthorized email test
        unauthorized_data = {
            'username': 'baduser',
            'email': 'baduser@gmail.com',
            'first_name': 'Bad',
            'last_name': 'User',
            'roll_no': '23E51A0000',
            'branch': 'CSE',
            'college': 'HITAM',
            'password': 'SecurePassword123!',
            'confirm_password': 'SecurePassword123!',
        }
        form = StudentSignUpForm(data=unauthorized_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

        # Authorized email test
        authorized_data = {
            'username': 'gooduser',
            'email': 'gooduser@hitam.org',
            'first_name': 'Good',
            'last_name': 'User',
            'roll_no': '23E51A9999',
            'branch': 'CSM',
            'college': 'HITAM',
            'password': 'SecurePassword123!',
            'confirm_password': 'SecurePassword123!',
        }
        form = StudentSignUpForm(data=authorized_data)
        self.assertTrue(form.is_valid())
        new_user = form.save()
        self.assertEqual(new_user.role, 'student')

    def test_admin_event_creation_broadcasts_notifications(self):
        """Test that creating an event sends notification to all students."""
        initial_notif_count = Notification.objects.filter(recipient=self.student).count()

        self.client.login(username='admin_test', password='password123')
        response = self.client.post(reverse('add_event'), {
            'title': 'HackFest 2026',
            'description': '36-hour hackathon for building student projects.',
            'category': 'HACKATHON',
            'date': (timezone.now() + datetime.timedelta(days=10)).strftime('%Y-%m-%dT%H:%M'),
            'venue': 'Tech Lab',
            'seats_available': 100,
            'tags': '#hackathon, #coding',
            'pros': 'Prizes and networking',
            'cons': 'Overnight stay',
        })

        self.assertEqual(response.status_code, 302)
        new_event = Event.objects.filter(title='HackFest 2026').first()
        self.assertIsNotNone(new_event)

        # Student should now have received a notification for this new event
        student_notifs = Notification.objects.filter(recipient=self.student, event=new_event)
        self.assertTrue(student_notifs.exists())

    def test_event_registration_flow(self):
        """Test student registering for an event with condition agreement."""
        self.client.login(username='23e51a6622', password='password123')

        response = self.client.post(reverse('event_register', args=[self.event.id]), {
            'agree_conditions': True,
            'name': 'Bonagiri Ravali',
            'roll_no': '23E51A6622',
            'branch': 'CSM',
            'year': '3rd Year',
            'college': 'HITAM',
        })

        self.assertEqual(response.status_code, 302)
        self.assertTrue(EventRegistration.objects.filter(event=self.event, student=self.student).exists())
        self.assertEqual(self.event.remaining_seats, 49)

        # Confirmation notification created
        confirm_notif = Notification.objects.filter(
            recipient=self.student,
            title='Registration Confirmed'
        )
        self.assertTrue(confirm_notif.exists())

    def test_ml_recommender(self):
        """Test that TF-IDF cosine similarity prioritizes events matching student interests."""
        recommender = EventRecommender()
        recommended = recommender.recommend_events(self.student, limit=3)
        self.assertTrue(len(recommended) > 0)
        # First recommended event should match student's interest in AI_ML
        self.assertEqual(recommended[0].category, 'AI_ML')

    def test_attendance_predictor(self):
        """Test ML attendance prediction engine returns calibrated positive integer."""
        predictor = AttendancePredictor()
        predicted = predictor.predict_attendance(self.event)
        self.assertIsInstance(predicted, int)
        self.assertGreater(predicted, 0)
