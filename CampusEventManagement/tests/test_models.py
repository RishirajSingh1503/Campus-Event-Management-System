import unittest
import os
import sys
from datetime import datetime, timedelta

# Add the parent directory to the path so we can import the app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models import User, College, Event, Registration, Attendance, Feedback
from config import TestConfig

class ModelTests(unittest.TestCase):

    def setUp(self):
        self.app = create_app(TestConfig)
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_college_model(self):
        # Create a college
        college = College(name="Test College", address="123 Test St", city="Test City", state="Test State")
        db.session.add(college)
        db.session.commit()
        
        # Retrieve the college
        retrieved_college = College.query.filter_by(name="Test College").first()
        
        # Test college attributes
        self.assertEqual(retrieved_college.name, "Test College")
        self.assertEqual(retrieved_college.address, "123 Test St")
        self.assertEqual(retrieved_college.city, "Test City")
        self.assertEqual(retrieved_college.state, "Test State")

    def test_user_model(self):
        # Create a college first
        college = College(name="Test College")
        db.session.add(college)
        db.session.commit()
        
        # Create a user
        user = User(username="testuser", email="test@example.com", 
                   first_name="Test", last_name="User", 
                   role="student", 
                   college_id=college.id)
        user.set_password("password123")
        db.session.add(user)
        db.session.commit()
        
        # Retrieve the user
        retrieved_user = User.query.filter_by(username="testuser").first()
        
        # Test user attributes
        self.assertEqual(retrieved_user.email, "test@example.com")
        self.assertEqual(retrieved_user.first_name, "Test")
        self.assertEqual(retrieved_user.last_name, "User")
        self.assertEqual(retrieved_user.role, "student")
        self.assertEqual(retrieved_user.college_id, college.id)
        
        # Test password hashing
        self.assertTrue(retrieved_user.check_password("password123"))
        self.assertFalse(retrieved_user.check_password("wrongpassword"))

    # Event type is now a string field in the Event model, not a separate model

    def test_event_model(self):
        # Create prerequisites
        college = College(name="Test College")
        db.session.add(college)
        
        user = User(username="organizer", email="organizer@example.com", role="admin", college_id=college.id)
        db.session.add(user)
        db.session.commit()
        
        # Create an event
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
            organizer_id=user.id,
            is_published=True
        )
        db.session.add(event)
        db.session.commit()
        
        # Retrieve the event
        retrieved_event = Event.query.filter_by(title="Test Event").first()
        
        # Test event attributes
        self.assertEqual(retrieved_event.title, "Test Event")
        self.assertEqual(retrieved_event.description, "This is a test event")
        self.assertEqual(retrieved_event.event_type, "Workshop")
        self.assertEqual(retrieved_event.start_time.year, 2023)
        self.assertEqual(retrieved_event.start_time.month, 12)
        self.assertEqual(retrieved_event.start_time.day, 1)
        self.assertEqual(retrieved_event.start_time.hour, 10)
        self.assertEqual(retrieved_event.location, "Test Location")
        self.assertEqual(retrieved_event.capacity, 50)
        self.assertEqual(retrieved_event.college_id, college.id)
        self.assertEqual(retrieved_event.organizer_id, user.id)
        self.assertTrue(retrieved_event.is_published)

    def test_registration_model(self):
        # Create prerequisites
        college = College(name="Test College")
        db.session.add(college)
        
        user = User(username="student", email="student@example.com", role="student", college_id=college.id)
        db.session.add(user)
        
        organizer = User(username="organizer", email="organizer@example.com", role="admin", college_id=college.id)
        db.session.add(organizer)
        db.session.commit()
        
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
            organizer_id=organizer.id,
            is_published=True
        )
        db.session.add(event)
        db.session.commit()
        
        # Create a registration
        registration = Registration(user_id=user.id, event_id=event.id)
        db.session.add(registration)
        db.session.commit()
        
        # Retrieve the registration
        retrieved_reg = Registration.query.filter_by(user_id=user.id, event_id=event.id).first()
        
        # Test registration attributes
        self.assertEqual(retrieved_reg.user_id, user.id)
        self.assertEqual(retrieved_reg.event_id, event.id)
        self.assertIsNotNone(retrieved_reg.registration_time)

    def test_attendance_model(self):
        # Create prerequisites
        college = College(name="Test College")
        db.session.add(college)
        
        user = User(username="student", email="student@example.com", role="student", college_id=college.id)
        db.session.add(user)
        
        organizer = User(username="organizer", email="organizer@example.com", role="admin", college_id=college.id)
        db.session.add(organizer)
        db.session.commit()
        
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
            organizer_id=organizer.id,
            is_published=True
        )
        db.session.add(event)
        
        registration = Registration(user_id=1, event_id=1)
        db.session.add(registration)
        db.session.commit()
        
        # Create attendance
        attendance = Attendance(user_id=user.id, event_id=event.id)
        db.session.add(attendance)
        db.session.commit()
        
        # Retrieve the attendance
        retrieved_att = Attendance.query.filter_by(user_id=user.id, event_id=event.id).first()
        
        # Test attendance attributes
        self.assertEqual(retrieved_att.user_id, user.id)
        self.assertEqual(retrieved_att.event_id, event.id)
        self.assertIsNotNone(retrieved_att.check_in_time)

    def test_feedback_model(self):
        # Create prerequisites
        college = College(name="Test College")
        db.session.add(college)
        
        user = User(username="student", email="student@example.com", role="student", college_id=college.id)
        db.session.add(user)
        
        organizer = User(username="organizer", email="organizer@example.com", role="admin", college_id=college.id)
        db.session.add(organizer)
        db.session.commit()
        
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
            organizer_id=organizer.id,
            is_published=True
        )
        db.session.add(event)
        
        registration = Registration(user_id=1, event_id=1)
        db.session.add(registration)
        db.session.commit()
        
        # Create feedback
        feedback = Feedback(
            user_id=user.id,
            event_id=event.id,
            rating=4,
            comment="Great event!"
        )
        db.session.add(feedback)
        db.session.commit()
        
        # Retrieve the feedback
        retrieved_fb = Feedback.query.filter_by(user_id=user.id, event_id=event.id).first()
        
        # Test feedback attributes
        self.assertEqual(retrieved_fb.user_id, user.id)
        self.assertEqual(retrieved_fb.event_id, event.id)
        self.assertEqual(retrieved_fb.rating, 4)
        self.assertEqual(retrieved_fb.comment, "Great event!")
        self.assertIsNotNone(retrieved_fb.submitted_at)

    def test_relationships(self):
        # Create test data with relationships
        college = College(name="Test College")
        db.session.add(college)
        db.session.commit()
        
        user = User(username="student", email="student@example.com", role="student", college_id=college.id)
        db.session.add(user)
        
        organizer = User(username="organizer", email="organizer@example.com", role="admin", college_id=college.id)
        db.session.add(organizer)
        db.session.commit()
        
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
            organizer_id=organizer.id,
            is_published=True
        )
        db.session.add(event)
        db.session.commit()
        
        registration = Registration(user_id=user.id, event_id=event.id)
        db.session.add(registration)
        db.session.commit()
        
        attendance = Attendance(user_id=user.id, event_id=event.id)
        db.session.add(attendance)
        
        feedback = Feedback(user_id=user.id, event_id=event.id, rating=5, comment="Excellent!")
        db.session.add(feedback)
        db.session.commit()
        
        # Test relationships
        # College -> Users
        self.assertEqual(len(college.users.all()), 2)
        
        # College -> Events
        self.assertEqual(len(college.events.all()), 1)
        
        # User -> College
        self.assertEqual(user.college.name, "Test College")
        
        # User -> Registrations
        self.assertEqual(len(user.registrations.all()), 1)
        
        # Event -> event_type
        self.assertEqual(event.event_type, "Workshop")
        
        # Event -> Organizer
        self.assertEqual(event.organizer.username, "organizer")
        
        # Event -> Registrations
        self.assertEqual(len(event.registrations.all()), 1)
        
        # Registration -> User
        self.assertEqual(registration.user.username, "student")
        
        # Registration -> Event
        self.assertEqual(registration.event.title, "Test Event")
        
        # User -> Attendance
        self.assertEqual(len(user.attendances.all()), 1)
        
        # User -> Feedback
        self.assertEqual(len(user.feedbacks.all()), 1)

if __name__ == "__main__":
    unittest.main()