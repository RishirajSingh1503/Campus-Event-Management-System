from app import create_app, db
from app.models.user import User
from app.models.event import Event
from app.models.registration import Registration
from app.models.attendance import Attendance
from app.models.feedback import Feedback
from app.models.college import College
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

app = create_app()

def init_db():
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Check if data already exists
        if User.query.first():
            print("Database already initialized!")
            return
        
        # Clear existing data if any
        db.session.query(Feedback).delete()
        db.session.query(Attendance).delete()
        db.session.query(Registration).delete()
        db.session.query(Event).delete()
        db.session.query(User).delete()
        db.session.query(College).delete()
        db.session.commit()
        # Create colleges
        college1 = College(
            name='Engineering College',
            address='123 Engineering Drive',
            city='University City',
            state='CA',
            country='USA'
        )
        college2 = College(
            name='Business School',
            address='456 Business Avenue',
            city='University City',
            state='CA',
            country='USA'
        )
        db.session.add_all([college1, college2])
        db.session.commit()
        
        # Create admin user
        admin = User(
            username='admin',
            email='admin@example.com',
            password_hash=generate_password_hash('admin'),
            is_admin=True,
            is_staff=True,
            college_id=college1.id
        )
        
        # Create regular user
        user = User(
            username='user',
            email='user@example.com',
            password_hash=generate_password_hash('user'),
            is_admin=False,
            is_staff=False,
            college_id=college2.id
        )
        
        db.session.add_all([admin, user])
        db.session.commit()
        
        # Create events
        now = datetime.now()
        
        # Past event
        past_event = Event(
            title='Past Workshop',
            description='This is a past workshop event',
            location='Room 101',
            start_time=now - timedelta(days=10),
            end_time=now - timedelta(days=10, hours=-2),
            event_type='Workshop',
            capacity=30,
            organizer_id=admin.id,
            college_id=college1.id,
            is_published=True
        )
        
        # Current event
        current_event = Event(
            title='Ongoing Conference',
            description='This is an ongoing conference',
            location='Main Hall',
            start_time=now - timedelta(hours=2),
            end_time=now + timedelta(hours=3),
            event_type='Conference',
            capacity=100,
            organizer_id=admin.id,
            college_id=college1.id,
            is_published=True
        )
        
        # Future event 1
        future_event1 = Event(
            title='Upcoming Seminar',
            description='Join us for an exciting seminar on new technologies',
            location='Lecture Hall A',
            start_time=now + timedelta(days=5),
            end_time=now + timedelta(days=5, hours=3),
            event_type='Seminar',
            capacity=50,
            organizer_id=admin.id,
            college_id=college2.id,
            is_published=True
        )
        
        # Future event 2
        future_event2 = Event(
            title='Cultural Festival',
            description='Annual cultural festival with performances and activities',
            location='Campus Grounds',
            start_time=now + timedelta(days=15),
            end_time=now + timedelta(days=17),
            event_type='Cultural',
            capacity=500,
            organizer_id=admin.id,
            college_id=college1.id,
            is_published=True
        )
        
        db.session.add_all([past_event, current_event, future_event1, future_event2])
        db.session.commit()
        
        # Create registrations
        registration1 = Registration(
            user_id=user.id,
            event_id=past_event.id,
            registration_time=now - timedelta(days=15)
        )
        
        registration2 = Registration(
            user_id=user.id,
            event_id=current_event.id,
            registration_time=now - timedelta(days=5)
        )
        
        registration3 = Registration(
            user_id=user.id,
            event_id=future_event1.id,
            registration_time=now
        )
        
        db.session.add_all([registration1, registration2, registration3])
        db.session.commit()
        
        # Create attendance for past event
        attendance = Attendance(
            user_id=user.id,
            event_id=past_event.id,
            check_in_time=past_event.start_time + timedelta(minutes=15)
        )
        
        db.session.add(attendance)
        db.session.commit()
        
        # Create feedback for past event
        feedback = Feedback(
            user_id=user.id,
            event_id=past_event.id,
            rating=4,
            comment='It was a great workshop, learned a lot!',
            submitted_at=past_event.end_time + timedelta(hours=1)
        )
        
        db.session.add(feedback)
        db.session.commit()
        
        print('Database initialized with test data!')

if __name__ == '__main__':
    init_db()