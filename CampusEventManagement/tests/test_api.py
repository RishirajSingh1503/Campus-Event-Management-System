import unittest
import os
import sys
import json
import werkzeug

# Add version attribute if it doesn't exist
if not hasattr(werkzeug, '__version__'):
    werkzeug.__version__ = '2.3.0'

# Add the parent directory to the path so we can import the app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models import User, College, Event, Registration
from config import TestConfig

class APITests(unittest.TestCase):

    # Set up and tear down for each test
    def setUp(self):
        self.app = create_app(TestConfig)
        self.app_context = self.app.app_context()
        self.app_context.push()
        self.client = self.app.test_client()
        db.create_all()
        self._create_test_data()
        self._login_admin()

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

    def _login_admin(self):
        self.client.post('/auth/login',
                        data=dict(username="admin", password="password"),
                        follow_redirects=True)

    def _login_student(self):
        self.client.post('/auth/login',
                        data=dict(username="student", password="password"),
                        follow_redirects=True)

    # Test API endpoints
    def test_get_events_api(self):
        response = self.client.get('/api/events')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['title'], 'Test Event')

    def test_get_event_api(self):
        event = Event.query.filter_by(title="Test Event").first()
        response = self.client.get(f'/api/events/{event.id}')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['title'], 'Test Event')
        self.assertEqual(data['description'], 'This is a test event')

    def test_create_event_api(self):
        college = College.query.filter_by(name="Test College").first()
        admin = User.query.filter_by(username="admin").first()
        
        from datetime import datetime
        event_data = {
            'title': 'New API Event',
            'description': 'This is a new event created via API',
            'event_type': 'Workshop',
            'start_time': '2023-12-15T14:00:00',
            'end_time': '2023-12-15T16:00:00',
            'location': 'API Test Location',
            'capacity': 30,
            'college_id': college.id,
            'organizer_id': admin.id,
            'is_published': True
        }
        
        response = self.client.post('/api/events',
                                  data=json.dumps(event_data),
                                  content_type='application/json')
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['title'], 'New API Event')
        
        # Verify event was created in database
        event = Event.query.filter_by(title='New API Event').first()
        self.assertIsNotNone(event)

    def test_update_event_api(self):
        event = Event.query.filter_by(title="Test Event").first()
        
        update_data = {
            'title': 'Updated Event Title',
            'description': 'This event was updated via API'
        }
        
        response = self.client.put(f'/api/events/{event.id}',
                                 data=json.dumps(update_data),
                                 content_type='application/json')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['title'], 'Updated Event Title')
        
        # Verify event was updated in database
        updated_event = Event.query.get(event.id)
        self.assertEqual(updated_event.title, 'Updated Event Title')
        self.assertEqual(updated_event.description, 'This event was updated via API')

    def test_delete_event_api(self):
        event = Event.query.filter_by(title="Test Event").first()
        
        response = self.client.delete(f'/api/events/{event.id}')
        self.assertEqual(response.status_code, 200)
        
        # Verify event was deleted from database
        deleted_event = Event.query.get(event.id)
        self.assertIsNone(deleted_event)

    def test_register_for_event_api(self):
        # First logout admin, then login student
        self.client.get('/auth/logout')
        self._login_student()
        
        event = Event.query.filter_by(title="Test Event").first()
        student = User.query.filter_by(username="student").first()
        
        response = self.client.post(f'/api/events/{event.id}/register')
        self.assertEqual(response.status_code, 201)
        
        # Verify registration was created
        registration = Registration.query.filter_by(user_id=student.id, event_id=event.id).first()
        self.assertIsNotNone(registration)

    def test_get_registrations_api(self):
        # First register a student
        event = Event.query.filter_by(title="Test Event").first()
        student = User.query.filter_by(username="student").first()
        registration = Registration(user_id=student.id, event_id=event.id)
        db.session.add(registration)
        db.session.commit()
        
        # Now test the API
        response = self.client.get(f'/api/events/{event.id}/registrations')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['user_id'], student.id)

if __name__ == "__main__":
    unittest.main()