import unittest
import os
import sys
import werkzeug

# Add the parent directory to the path so we can import the app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Add version attribute if it doesn't exist
if not hasattr(werkzeug, '__version__'):
    werkzeug.__version__ = '2.3.0'

from app import create_app, db
from app.models import User, College, Event, Registration
from config import TestConfig

class BasicTests(unittest.TestCase):

    # Set up and tear down for each test
    def setUp(self):
        self.app = create_app(TestConfig)
        self.app_context = self.app.app_context()
        self.app_context.push()
        self.client = self.app.test_client()
        db.create_all()
        self._create_test_data()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def _create_test_data(self):
        # Create test college
        college = College(name="Test College", address="123 Test St", city="Test City", state="Test State")
        db.session.add(college)
        db.session.commit()

        # Create test users
        admin = User(username="admin", email="admin@test.com", first_name="Admin", last_name="User", 
                    role="admin", college_id=college.id)
        admin.set_password("password")
        
        student = User(username="student", email="student@test.com", first_name="Student", last_name="User", 
                      role="student", college_id=college.id)
        student.set_password("password")
        
        db.session.add_all([admin, student])
        db.session.commit()

        # Create test event
        from datetime import datetime
        event = Event(
            title="Test Event",
            description="This is a test event",
            event_type="Workshop",
            start_time=datetime(2023, 12, 1, 10, 0),
            end_time=datetime(2023, 12, 1, 12, 0),
            location="Test Location",
            capacity=50,
            college_id=college.id,
            organizer_id=admin.id,
            is_published=True
        )
        db.session.add(event)
        db.session.commit()

    # Test home page
    def test_home_page(self):
        response = self.client.get('/', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Campus Event Management', response.data)

    # Test login page
    def test_login_page(self):
        response = self.client.get('/auth/login', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Login', response.data)

    # Test user login
    def test_login(self):
        response = self.client.post('/auth/login',
                                   data=dict(username="student", password="password"),
                                   follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Welcome back', response.data)

    # Test invalid login
    def test_invalid_login(self):
        response = self.client.post('/auth/login',
                                   data=dict(username="student", password="wrong_password"),
                                   follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Invalid username or password', response.data)

    # Test events page
    def test_events_page(self):
        response = self.client.get('/events', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Events', response.data)
        self.assertIn(b'Test Event', response.data)

    # Test event details page
    def test_event_details(self):
        # Get the test event
        event = Event.query.filter_by(title="Test Event").first()
        response = self.client.get(f'/events/{event.id}', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Test Event', response.data)
        self.assertIn(b'This is a test event', response.data)

    # Test registration for an event
    def test_event_registration(self):
        # Login as student
        self.client.post('/auth/login',
                        data=dict(username="student", password="password"),
                        follow_redirects=True)
        
        # Get the test event
        event = Event.query.filter_by(title="Test Event").first()
        
        # Register for the event
        response = self.client.post(f'/events/{event.id}/register',
                                  follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'successfully registered', response.data)
        
        # Check if registration was created
        student = User.query.filter_by(username="student").first()
        registration = Registration.query.filter_by(user_id=student.id, event_id=event.id).first()
        self.assertIsNotNone(registration)

    # Test admin access
    def test_admin_access(self):
        # Login as admin
        self.client.post('/auth/login',
                        data=dict(username="admin", password="password"),
                        follow_redirects=True)
        
        # Access admin dashboard
        response = self.client.get('/admin/dashboard', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Admin Dashboard', response.data)

    # Test non-admin access to admin pages
    def test_non_admin_access(self):
        # Login as student
        self.client.post('/auth/login',
                        data=dict(username="student", password="password"),
                        follow_redirects=True)
        
        # Try to access admin dashboard
        response = self.client.get('/admin/dashboard', follow_redirects=True)
        self.assertEqual(response.status_code, 403)  # Should get forbidden error

if __name__ == "__main__":
    unittest.main()