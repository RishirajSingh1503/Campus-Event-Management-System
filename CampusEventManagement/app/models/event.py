from app import db
from datetime import datetime

class Event(db.Model):
    __tablename__ = 'events'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text)
    location = db.Column(db.String(128))
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    event_type = db.Column(db.String(64))  # 'academic', 'cultural', 'sports', 'workshop', etc.
    capacity = db.Column(db.Integer, default=0)  # 0 means unlimited
    image_url = db.Column(db.String(256))
    organizer_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    college_id = db.Column(db.Integer, db.ForeignKey('colleges.id'))
    is_published = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    registrations = db.relationship('Registration', backref='event', lazy='dynamic', cascade='all, delete-orphan')
    attendances = db.relationship('Attendance', backref='event', lazy='dynamic', cascade='all, delete-orphan')
    feedbacks = db.relationship('Feedback', backref='event', lazy='dynamic', cascade='all, delete-orphan')
    organizer = db.relationship('User', backref='organized_events')
    
    def __repr__(self):
        return f'<Event {self.title}>'
    
    def is_upcoming(self):
        return self.start_time > datetime.utcnow()
    
    def is_ongoing(self):
        now = datetime.utcnow()
        return self.start_time <= now <= self.end_time
    
    def is_past(self):
        return self.end_time < datetime.utcnow()
    
    def get_registration_count(self):
        return self.registrations.count()
    
    def get_attendance_count(self):
        return self.attendances.count()
    
    def get_attendance_percentage(self):
        registrations = self.get_registration_count()
        if registrations == 0:
            return 0
        return (self.get_attendance_count() / registrations) * 100
    
    def get_average_rating(self):
        feedbacks = self.feedbacks.all()
        if not feedbacks:
            return 0
        return sum(f.rating for f in feedbacks) / len(feedbacks)
    
    def is_full(self):
        if self.capacity == 0:  # Unlimited capacity
            return False
        return self.get_registration_count() >= self.capacity
    
    def can_register(self, user):
        if self.is_past() or self.is_full():
            return False
        # Check if user is already registered
        return not self.registrations.filter_by(user_id=user.id).first()